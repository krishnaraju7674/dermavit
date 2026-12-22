"""Inference-only implementation of the two bundled timm ViT-Tiny checkpoints.

Use the original key names so load_state_dict remains strict. Training and other
backbones still use timm. Avoid importing the training stack on small servers.
"""
import torch
from torch import nn
from torch.nn import functional as F


class Attention(nn.Module):
    def __init__(self):
        super().__init__()
        self.qkv = nn.Linear(192, 576)
        self.proj = nn.Linear(192, 192)

    def forward(self, x):
        batch, length, width = x.shape
        q, k, v = self.qkv(x).view(batch, length, 3, 3, 64).permute(2, 0, 3, 1, 4)
        context = F.scaled_dot_product_attention(q, k, v)
        return self.proj(context.transpose(1, 2).reshape(batch, length, width))


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1 = nn.LayerNorm(192, eps=1e-6)
        self.attn = Attention()
        self.norm2 = nn.LayerNorm(192, eps=1e-6)
        self.mlp = nn.Module()
        self.mlp.fc1 = nn.Linear(192, 768)
        self.mlp.fc2 = nn.Linear(768, 192)

    def forward(self, x):
        x = x + self.attn(self.norm1(x))
        return x + self.mlp.fc2(F.gelu(self.mlp.fc1(self.norm2(x))))


class TinyViT(nn.Module):
    num_features = 192

    def __init__(self, size):
        super().__init__()
        self.patch_embed = nn.Module()
        self.patch_embed.proj = nn.Conv2d(3, 192, 16, stride=16)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, 192))
        self.pos_embed = nn.Parameter(torch.zeros(1, (size // 16)**2 + 1, 192))
        self.blocks = nn.Sequential(*(Block() for _ in range(12)))
        self.norm = nn.LayerNorm(192, eps=1e-6)

    def forward(self, image):
        patches = self.patch_embed.proj(image).flatten(2).transpose(1, 2)
        tokens = torch.cat([self.cls_token.expand(len(image), -1, -1), patches], dim=1)
        return self.norm(self.blocks(tokens + self.pos_embed))[:, 0]
