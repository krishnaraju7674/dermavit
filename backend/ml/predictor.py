"""Inference service: loads the checkpoint once and produces prediction + explanations."""
import logging
import threading
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from . import cdss
from .clinical import clean, encode, feature_labels, feature_names
from .constants import DISEASES, SEVERITIES
from .explain import forward_with_activation, grad_cam, shap_clinical
from .model import MultimodalViT
from .preprocessing import preprocess_pil
from .synthetic import sample_background

log = logging.getLogger("predictor")
torch.set_num_threads(1)
import cv2
cv2.setNumThreads(1)


class Predictor:
    def __init__(self, checkpoint: Path):
        self.lock = threading.Lock()
        self.trained_on = "untrained"
        self.metrics = {}
        if Path(checkpoint).exists():
            ck = torch.load(checkpoint, map_location="cpu", weights_only=True)
            cfg = ck["config"]
            self.model = MultimodalViT(cfg["backbone"], cfg["img_size"], pretrained=False, inference_only=True)
            self.model.load_state_dict(ck["state_dict"])
            self.trained_on = ck.get("data_kind", "unknown")
            self.metrics = ck.get("metrics", {})
            log.info("Loaded %s (trained on %s data)", checkpoint, self.trained_on)
        else:
            log.warning("No checkpoint at %s - using RANDOM weights. Run `python -m ml.train --synthetic 60`.", checkpoint)
            self.model = MultimodalViT()
        photos = Path(checkpoint).with_name("photos.pt")
        if self.trained_on == "synthetic" and photos.exists():
            from .photo_model import PhotoFusion
            self.model = PhotoFusion(self.model, photos)
            self.trained_on = "real photos + synthetic clinical"
            log.info("Loaded photo classifier %s", photos)
        self.model.eval().requires_grad_(False)
        self.img_size = self.model.img_size
        self.names, self.labels = feature_names(), feature_labels()
        self.background = sample_background(30)

    @property
    def model_version(self) -> str:
        return f"{self.model.backbone_name}@{self.img_size}px ({self.trained_on} data)"

    @property
    def is_demo(self) -> bool:
        return self.trained_on in ("untrained", "synthetic", "real photos + synthetic clinical")

    def predict(self, image: Image.Image, clinical_raw: dict, heatmap_path: Path) -> dict:
        clinical = clean(clinical_raw)
        vec = encode(clinical)
        x, rgb = preprocess_pil(image, self.img_size)
        clin_t = torch.from_numpy(vec).unsqueeze(0)

        with self.lock:
            with torch.enable_grad():
                ld, ls, emb, activation = forward_with_activation(self.model, x, clin_t)
            dprob = ld.detach().softmax(-1)[0].numpy()
            sprob = ls.softmax(-1)[0].numpy()
            di, si = int(dprob.argmax()), int(sprob.argmax())

            try:
                grad_cam(ld, activation, rgb, di, heatmap_path)
                heatmap = True
            except Exception:  # explanation must never break a prediction
                log.exception("Grad-CAM failed")
                heatmap = False
            try:
                display = {**clinical, **{f"sex_{s}": int(clinical["sex"] == s) for s in ("male", "female", "other")}}
                shap_rows = shap_clinical(self.model, emb, vec, di, self.background, self.names, self.labels, display)
            except Exception:
                log.exception("SHAP failed")
                shap_rows = []

        disease, severity = DISEASES[di], SEVERITIES[si]
        return {
            "disease": disease,
            "confidence": float(dprob[di]),
            "severity": severity,
            "severity_confidence": float(sprob[si]),
            "disease_probs": {d: float(p) for d, p in zip(DISEASES, dprob)},
            "severity_probs": {s: float(p) for s, p in zip(SEVERITIES, sprob)},
            "shap": shap_rows,
            "has_heatmap": heatmap,
            "clinical": clinical,
            "recommendations": cdss.recommend(disease, severity, clinical, float(dprob[di])),
            "model_version": self.model_version,
            "demo_model": self.is_demo,
        }
