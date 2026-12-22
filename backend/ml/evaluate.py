"""Evaluate the checkpoint on a fresh, held-out synthetic test set (different seed from training).

    python -m ml.evaluate --per-class 40 --out ../../documents/results

Writes metrics.json plus confusion-matrix / per-class figures. With a real dataset, adapt
`generate_records` to your test split.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix

from .clinical import encode
from .constants import DISEASES, SEVERITIES
from .predictor import Predictor
from .preprocessing import eval_transform
from .synthetic import generate_records
from . import train as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-class", type=int, default=40)
    ap.add_argument("--seed", type=int, default=999)
    ap.add_argument("--checkpoint", type=Path, default=T.CKPT_DIR / "best_model.pt")
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    pred = Predictor(a.checkpoint)
    model, size = pred.model, pred.img_size
    tf = eval_transform(size)
    yd, pd_, ys, ps, conf = [], [], [], [], []
    img_only_pd = []
    for img, clin, d, s in generate_records(a.per_class, size, a.seed):
        x = torch.from_numpy(tf(image=img)["image"]).permute(2, 0, 1).unsqueeze(0).float()
        c = torch.from_numpy(encode(clin)).unsqueeze(0)
        with torch.no_grad():
            ld, ls = model(x, c)
            # ablations: zero out one modality
            ld_img, _ = model(x, torch.zeros_like(c))
        p = ld.softmax(-1)[0]
        yd.append(d); pd_.append(int(p.argmax())); conf.append(float(p.max()))
        ys.append(s); ps.append(int(ls.argmax(1)))
        img_only_pd.append(int(ld_img.argmax(1)))

    rep_d = classification_report(yd, pd_, target_names=DISEASES, output_dict=True, zero_division=0)
    rep_s = classification_report(ys, ps, target_names=SEVERITIES, output_dict=True, zero_division=0)
    out = {
        "n_test": len(yd), "seed": a.seed, "checkpoint_data_kind": pred.trained_on,
        "disease_accuracy": rep_d["accuracy"], "disease_macro_f1": rep_d["macro avg"]["f1-score"],
        "severity_accuracy": rep_s["accuracy"], "severity_macro_f1": rep_s["macro avg"]["f1-score"],
        "image_only_disease_accuracy": float(np.mean(np.array(img_only_pd) == np.array(yd))),
        "mean_confidence": float(np.mean(conf)),
        "disease_report": rep_d, "severity_report": rep_s,
        "disease_confusion": confusion_matrix(yd, pd_).tolist(),
        "severity_confusion": confusion_matrix(ys, ps).tolist(),
        "confidences": conf, "correct": [int(a_ == b_) for a_, b_ in zip(yd, pd_)],
    }
    (a.out / "metrics.json").write_text(json.dumps(out, indent=1))
    print(f"disease acc {out['disease_accuracy']:.3f} f1 {out['disease_macro_f1']:.3f} | "
          f"severity acc {out['severity_accuracy']:.3f} | image-only (clinical zeroed) {out['image_only_disease_accuracy']:.3f}")


if __name__ == "__main__":
    main()
