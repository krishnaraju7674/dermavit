"""Explainable AI: Grad-CAM heat-maps on the image and SHAP values on the clinical features."""
import numpy as np
import shap
import torch
import torch.nn as nn
from PIL import Image
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget


class _ImageOnly(nn.Module):
    """Fixes the clinical vector so Grad-CAM sees a plain image -> disease-logits model."""

    def __init__(self, model, clinical: torch.Tensor):
        super().__init__()
        self.model, self.clinical = model, clinical

    def forward(self, x):
        return self.model(x, self.clinical.expand(x.shape[0], -1))[0]


def _target_layer_and_transform(model):
    bb = model.backbone
    if hasattr(bb, "blocks") and hasattr(bb, "patch_embed"):  # ViT family
        grid = bb.patch_embed.grid_size[0]

        def reshape(t):
            n = grid * grid
            t = t[:, -n:, :].reshape(t.size(0), grid, grid, t.size(2)) if t.ndim == 3 else t
            return t.permute(0, 3, 1, 2)

        return bb.blocks[-1].norm1, reshape
    # Swin family: feature maps are already (B, H, W, C)
    return bb.layers[-1].blocks[-1].norm1, lambda t: t.permute(0, 3, 1, 2)


def grad_cam(model, x: torch.Tensor, rgb: np.ndarray, clinical: torch.Tensor, class_idx: int, out_path):
    """Saves heat-map overlay PNG. rgb is float32 [H,W,3] in 0..1 (same size as x)."""
    layer, reshape = _target_layer_and_transform(model)
    wrapper = _ImageOnly(model, clinical).eval()
    with torch.enable_grad():
        with GradCAM(model=wrapper, target_layers=[layer], reshape_transform=reshape) as cam:
            heat = cam(input_tensor=x.clone(), targets=[ClassifierOutputTarget(class_idx)])[0]
    overlay = show_cam_on_image(rgb, heat, use_rgb=True, image_weight=0.55)
    Image.fromarray(overlay).resize((448, 448), Image.BICUBIC).save(out_path)
    return heat


def shap_clinical(model, x, clin_vec: np.ndarray, class_idx: int, background: np.ndarray,
                  names: list[str], labels: dict, display_values: dict, top_k: int = 10, nsamples: int = 150):
    """Kernel-SHAP on the clinical branch with the image embedding frozen.

    Returns the top_k features sorted by |SHAP|; positive = pushes towards the predicted disease.
    """
    with torch.no_grad():
        emb = model.encode_image(x)

    def f(X):
        t = torch.from_numpy(np.asarray(X, dtype=np.float32))
        with torch.no_grad():
            logits, _ = model.head_from_embeddings(emb.expand(len(t), -1), t)
            return logits.softmax(-1)[:, class_idx].numpy()

    explainer = shap.KernelExplainer(f, background)
    sv = explainer.shap_values(clin_vec[None, :], nsamples=nsamples, silent=True)
    sv = np.asarray(sv[0] if isinstance(sv, list) else sv).reshape(-1)
    rows = [
        {"feature": n, "label": labels.get(n, n), "value": display_values.get(n), "shap": float(v)}
        for n, v in zip(names, sv)
    ]
    rows.sort(key=lambda r: abs(r["shap"]), reverse=True)
    return rows[:top_k]
