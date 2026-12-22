"""Image preprocessing: resize, light noise reduction, normalisation (OpenCV / Albumentations)."""
from __future__ import annotations
import cv2
import numpy as np
import torch
from PIL import Image

MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)


def denoise(rgb: np.ndarray) -> np.ndarray:
    """Cheap noise reduction that keeps lesion edges."""
    return cv2.bilateralFilter(rgb, d=5, sigmaColor=40, sigmaSpace=40)


def eval_transform(img_size: int) -> A.Compose:
    import albumentations as A
    return A.Compose([A.Resize(img_size, img_size), A.Normalize(mean=MEAN, std=STD)])


def train_transform(img_size: int) -> A.Compose:
    import albumentations as A
    return A.Compose(
        [
            A.RandomResizedCrop(size=(img_size, img_size), scale=(0.7, 1.0)),
            A.HorizontalFlip(),
            A.Rotate(limit=20, p=0.5),
            A.ColorJitter(0.2, 0.2, 0.2, 0.02, p=0.6),
            A.Normalize(mean=MEAN, std=STD),
        ]
    )


def preprocess_pil(img: Image.Image, img_size: int):
    """Returns (model_tensor [1,3,H,W], display_rgb float32 [H,W,3] in 0..1)."""
    rgb = np.array(img.convert("RGB"))
    rgb = denoise(cv2.resize(rgb, (img_size, img_size), interpolation=cv2.INTER_AREA))
    display = rgb.astype(np.float32) / 255.0
    norm = (rgb.astype(np.float32) - np.asarray(MEAN, np.float32)*255) * (1 / (np.asarray(STD, np.float32)*255))
    tensor = torch.from_numpy(norm).permute(2, 0, 1).unsqueeze(0).float()
    return tensor, display
