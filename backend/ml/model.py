"""Multimodal fusion network: ViT / Swin image backbone + clinical MLP -> dual heads."""
import torch
import torch.nn as nn

from .clinical import NUM_CLINICAL
from .constants import DISEASES, SEVERITIES


class MultimodalViT(nn.Module):
    """Intermediate-fusion model.

    image  -> timm backbone (ViT/Swin) -> projection (256)
    clinic -> MLP                       -> projection (128)
    concat(256+128) -> fusion MLP -> [disease head, severity head]
    """

    def __init__(
        self,
        backbone: str = "vit_tiny_patch16_224",
        img_size: int = 112,
        pretrained: bool = False,
        n_clinical: int = NUM_CLINICAL,
        n_diseases: int = len(DISEASES),
        n_severity: int = len(SEVERITIES),
        inference_only: bool = False,
    ):
        super().__init__()
        self.backbone_name = backbone
        self.img_size = img_size
        if inference_only and backbone == "vit_tiny_patch16_224" and not pretrained:
            from .tiny_inference import TinyViT
            self.backbone = TinyViT(img_size)
        else:
            import timm
            self.backbone = timm.create_model(
                backbone, pretrained=pretrained, num_classes=0, img_size=img_size
            )
        feat = self.backbone.num_features
        self.img_proj = nn.Sequential(nn.Linear(feat, 256), nn.GELU(), nn.Dropout(0.1))
        self.clin_mlp = nn.Sequential(
            nn.Linear(n_clinical, 64), nn.ReLU(), nn.Dropout(0.1), nn.Linear(64, 128), nn.ReLU()
        )
        self.fusion = nn.Sequential(nn.Linear(256 + 128, 256), nn.GELU(), nn.Dropout(0.2))
        self.disease_head = nn.Linear(256, n_diseases)
        self.severity_head = nn.Linear(256, n_severity)

    # --- pieces are exposed separately so SHAP can reuse a frozen image embedding ---
    def encode_image(self, image: torch.Tensor) -> torch.Tensor:
        return self.img_proj(self.backbone(image))

    def head_from_embeddings(self, img_emb: torch.Tensor, clinical: torch.Tensor):
        fused = self.fusion(torch.cat([img_emb, self.clin_mlp(clinical)], dim=1))
        return self.disease_head(fused), self.severity_head(fused)

    def forward(self, image: torch.Tensor, clinical: torch.Tensor):
        return self.head_from_embeddings(self.encode_image(image), clinical)

    def config(self) -> dict:
        return {"backbone": self.backbone_name, "img_size": self.img_size}
