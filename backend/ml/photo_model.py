"""Research-only photo classifier with bounded legacy symptom adjustment."""
import timm
import torch
from torch import nn
from .clinical import encode
from .constants import DISEASES


class PhotoFusion(nn.Module):
    img_size = 224
    backbone_name = "ViT-Tiny"

    def __init__(self, legacy, path):
        super().__init__()
        ck = torch.load(path, map_location="cpu", weights_only=True)
        if ck["labels"] != DISEASES:
            raise ValueError("Photo classifier labels differ from the API")
        self.backbone = timm.create_model("vit_tiny_patch16_224", num_classes=0)
        self.backbone.load_state_dict(ck["backbone"])
        self.head = nn.Linear(self.backbone.num_features, len(DISEASES))
        self.head.load_state_dict(ck["head"])
        self.legacy = legacy
        self.register_buffer("reference", torch.from_numpy(encode({}))[None])

    def encode_image(self, image):
        logits = self.head(self.backbone(image))
        small = nn.functional.interpolate(image, size=self.legacy.img_size, mode="area")
        return torch.cat([logits, self.legacy.encode_image(small)], dim=1)

    def head_from_embeddings(self, emb, clinical):
        visual, previous = emb.split([len(DISEASES), 256], dim=1)
        raw, severity = self.legacy.head_from_embeddings(previous, clinical)
        baseline, _ = self.legacy.head_from_embeddings(previous, self.reference.expand_as(clinical))
        # Research heuristic, not calibrated against real patient histories.
        return visual + 0.25 * torch.tanh(raw - baseline), severity

    def forward(self, image, clinical):
        return self.head_from_embeddings(self.encode_image(image), clinical)
