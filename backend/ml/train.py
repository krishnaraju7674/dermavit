"""Training script for the multimodal ViT.

Examples (run from the backend/ folder):

  # 1) No dataset needed - synthetic demo data (this produced the shipped demo checkpoint)
  python -m ml.train --synthetic 60 --epochs 12

  # 2) Real images:  data/images/<Disease Name>/*.jpg   (folder names = ml/constants.py DISEASES)
  #    optional data/clinical.csv with columns: filename + feature names + severity (Mild/Moderate/Severe)
  python -m ml.train --data-dir data/images --clinical-csv data/clinical.csv \
         --backbone vit_base_patch16_224 --img-size 224 --pretrained --epochs 20
"""
import argparse
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Dataset

from .clinical import encode
from .constants import DISEASES, SEVERITIES
from .model import MultimodalViT
from .preprocessing import eval_transform, train_transform
from .synthetic import generate_records, make_image, sample_clinical

CKPT_DIR = Path(__file__).resolve().parent / "checkpoints"


class SkinDataset(Dataset):
    def __init__(self, records, img_size, train):
        self.records, self.train = records, train
        self.tf = train_transform(img_size) if train else eval_transform(img_size)

    def __len__(self):
        return len(self.records)

    def __getitem__(self, i):
        img, clin, dz, sev = self.records[i]
        if isinstance(img, (str, Path)):
            img = np.array(Image.open(img).convert("RGB"))
        x = self.tf(image=img)["image"]
        return (
            torch.from_numpy(x).permute(2, 0, 1).float(),
            torch.from_numpy(encode(clin)),
            dz,
            sev,
        )


def load_folder_records(data_dir: Path, clinical_csv: Path | None, seed: int):
    rng = np.random.default_rng(seed)
    table = pd.read_csv(clinical_csv).set_index("filename") if clinical_csv else None
    records = []
    for di, dz in enumerate(DISEASES):
        for p in sorted((data_dir / dz).glob("*")):
            if p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            if table is not None and p.name in table.index:
                row = table.loc[p.name].to_dict()
                sev = SEVERITIES.index(str(row.get("severity", "Mild")).capitalize())
                records.append((p, row, di, sev))
            else:  # no clinical data supplied -> synthesise plausible symptoms (documented limitation)
                sev = int(rng.choice(3, p=[0.4, 0.38, 0.22]))
                records.append((p, sample_clinical(dz, sev, rng), di, sev))
    return records


def evaluate(model, loader, device):
    model.eval()
    yd, pd_, ys, ps = [], [], [], []
    with torch.no_grad():
        for x, c, d, s in loader:
            ld, ls = model(x.to(device), c.to(device))
            pd_ += ld.argmax(1).cpu().tolist(); yd += d.tolist()
            ps += ls.argmax(1).cpu().tolist(); ys += s.tolist()
    return {
        "disease_acc": accuracy_score(yd, pd_),
        "disease_f1": f1_score(yd, pd_, average="macro"),
        "severity_acc": accuracy_score(ys, ps),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", type=int, default=0, help="images per class of synthetic data")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--clinical-csv", type=Path)
    ap.add_argument("--backbone", default="vit_tiny_patch16_224")
    ap.add_argument("--img-size", type=int, default=112)
    ap.add_argument("--pretrained", action="store_true")
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    if a.synthetic:
        records = list(generate_records(a.synthetic, a.img_size, a.seed))
        data_kind = "synthetic"
    elif a.data_dir:
        records = load_folder_records(a.data_dir, a.clinical_csv, a.seed)
        data_kind = "real"
    else:
        ap.error("give --synthetic N or --data-dir")
    print(f"{len(records)} samples ({data_kind}) on {device}")

    tr, va = train_test_split(records, test_size=0.2, random_state=a.seed, stratify=[r[2] for r in records])
    tl = DataLoader(SkinDataset(tr, a.img_size, True), batch_size=a.batch_size, shuffle=True)
    vl = DataLoader(SkinDataset(va, a.img_size, False), batch_size=a.batch_size)

    model = MultimodalViT(a.backbone, a.img_size, a.pretrained).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.epochs * len(tl))
    ce = nn.CrossEntropyLoss(label_smoothing=0.05)

    best = -1.0
    CKPT_DIR.mkdir(exist_ok=True)
    for ep in range(1, a.epochs + 1):
        model.train(); tot = 0.0
        for x, c, d, s in tl:
            x, c, d, s = x.to(device), c.to(device), d.to(device), s.to(device)
            ld, ls = model(x, c)
            loss = ce(ld, d) + 0.5 * ce(ls, s)  # dual-head objective
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
            tot += loss.item()
        m = evaluate(model, vl, device)
        print(f"epoch {ep:02d} loss {tot/len(tl):.3f} | " + " ".join(f"{k} {v:.3f}" for k, v in m.items()))
        if m["disease_f1"] >= best:
            best = m["disease_f1"]
            torch.save(
                {"state_dict": model.state_dict(), "config": model.config(), "metrics": m,
                 "data_kind": data_kind, "diseases": DISEASES, "severities": SEVERITIES},
                CKPT_DIR / "best_model.pt",
            )
    print("saved", CKPT_DIR / "best_model.pt", "best macro-F1", round(best, 3))


if __name__ == "__main__":
    main()
