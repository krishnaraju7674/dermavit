"""Grad-CAM and sampled Kernel SHAP using a shared image embedding."""
import cv2
import numpy as np
import torch
from PIL import Image


def forward_with_activation(model, image, clinical):
    # Only the last block needs a gradient graph for Grad-CAM.
    bb = model.backbone
    vit = hasattr(bb, "blocks")
    target = bb.blocks[-1].norm1 if vit else bb.layers[-1].blocks[-1].norm1
    captured = []

    def capture(module, args, output):
        activation = output.detach().requires_grad_(True)
        captured.append(activation)
        return activation

    hook = target.register_forward_hook(capture)
    try:
        emb = model.encode_image(image)
        logits, severity = model.head_from_embeddings(emb, clinical)
        return logits, severity.detach(), emb.detach(), captured[0]
    finally:
        hook.remove()


def grad_cam(logits, activation, rgb, class_idx, out_path):
    gradient, = torch.autograd.grad(logits[0, class_idx], activation)
    features = activation.detach()
    if features.ndim == 3:
        # Exclude the ViT class token.
        side = int((features.shape[1] - 1) ** 0.5)
        features = features[:, -side*side:].reshape(1, side, side, -1)
        gradient = gradient[:, -side*side:].reshape_as(features)
    weights = gradient.mean((1, 2), keepdim=True)
    heat = (features * weights).sum(-1).relu()[0].numpy()
    heat = (heat - heat.min()) / (np.ptp(heat) + 1e-7)
    heat = cv2.resize(heat, (rgb.shape[1], rgb.shape[0]))
    colors = cv2.applyColorMap(np.uint8(255 * heat), cv2.COLORMAP_JET)
    overlay = 0.55 * rgb + 0.45 * colors[:, :, ::-1].astype(np.float32) / 255
    Image.fromarray(np.uint8(255 * overlay / max(float(overlay.max()), 1e-8))).resize(
        (448, 448), Image.Resampling.BICUBIC).save(out_path)


def kernel_shap(score, point, background, nsamples):
    """Fit the Shapley kernel regression with exact empty/full constraints."""
    n = len(point)
    rng = np.random.default_rng(42)
    # Enumerate singletons and complements. Sample intermediate sizes in
    # proportion to their aggregate kernel mass, pairing complementary masks.
    eye = np.eye(n, dtype=bool)
    sizes = np.arange(2, n-1)
    mass = 1.0 / (sizes * (n - sizes))
    count = max(1, (nsamples - 2*n) // 2)
    chosen = rng.choice(sizes, size=count, p=mass / mass.sum())
    sampled = rng.random((count, n)).argsort(axis=1) < chosen[:, None]
    masks = np.vstack([eye, ~eye, sampled, ~sampled])
    weights = np.sqrt(np.r_[np.full(2*n, 1/(n*(n-1))),
                             np.full(2*count, mass.sum()/(2*count))])
    baseline = score(background).mean()
    delta = score(point[None])[0] - baseline
    values = []
    for start in range(0, len(masks), 4):
        batch = np.where(masks[start:start+4, None, :], point, background)
        values.extend(score(batch.reshape(-1, n)).reshape(len(batch), -1).mean(axis=1))
    # Eliminate the last coefficient using sum(phi) = f(x) - E[f].
    design = masks.astype(float)
    a = design[:, :-1] - design[:, -1:]
    b = np.asarray(values) - baseline - design[:, -1] * delta
    phi = np.linalg.lstsq(a * weights[:, None], b * weights, rcond=None)[0]
    return np.r_[phi, delta - phi.sum()]


@torch.no_grad()
def shap_clinical(model, emb, clin_vec, class_idx, background, names, labels,
                  display_values, top_k=10, nsamples=150):
    def score(batch):
        t = torch.as_tensor(batch, dtype=torch.float32)
        logits, _ = model.head_from_embeddings(emb.expand(len(t), -1), t)
        return logits.softmax(-1)[:, class_idx].numpy()

    sv = kernel_shap(score, clin_vec, background, nsamples)
    rows = [{"feature": n, "label": labels.get(n, n), "value": display_values.get(n),
             "shap": float(v)} for n, v in zip(names, sv)]
    return sorted(rows, key=lambda r: abs(r["shap"]), reverse=True)[:top_k]
