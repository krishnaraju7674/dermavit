"""Cleaning / encoding of tabular clinical symptoms into a fixed-length feature vector."""
import math

import numpy as np

from .constants import BINARY_FEATURES, NUMERIC_FEATURES, SEX_OPTIONS


def feature_names() -> list[str]:
    return (
        [f["name"] for f in NUMERIC_FEATURES]
        + [f["name"] for f in BINARY_FEATURES]
        + [f"sex_{s}" for s in SEX_OPTIONS]
    )


def feature_labels() -> dict[str, str]:
    labels = {f["name"]: f["label"] for f in NUMERIC_FEATURES + BINARY_FEATURES}
    for s in SEX_OPTIONS:
        labels[f"sex_{s}"] = f"Sex: {s}"
    return labels


NUM_CLINICAL = len(feature_names())


def clean(raw: dict) -> dict:
    """Fill defaults, clip ranges and coerce types."""
    out: dict = {}
    for f in NUMERIC_FEATURES:
        try:
            v = float(raw.get(f["name"], f["default"]))
        except (TypeError, ValueError):
            v = float(f["default"])
        if math.isnan(v):
            v = float(f["default"])
        out[f["name"]] = min(max(v, f["min"]), f["max"])
    for f in BINARY_FEATURES:
        out[f["name"]] = 1 if str(raw.get(f["name"], 0)).lower() in ("1", "true", "yes", "on") else 0
    sex = str(raw.get("sex", "other")).lower()
    out["sex"] = sex if sex in SEX_OPTIONS else "other"
    return out


def encode(raw: dict) -> np.ndarray:
    """Dict of symptoms -> normalised float32 vector (length NUM_CLINICAL)."""
    d = clean(raw)
    vec: list[float] = []
    for f in NUMERIC_FEATURES:
        v = d[f["name"]]
        if f["name"] == "lesion_count":  # heavy tailed -> log scale
            vec.append(math.log1p(v) / math.log1p(f["max"]))
        else:
            vec.append((v - f["min"]) / (f["max"] - f["min"]))
    vec += [float(d[f["name"]]) for f in BINARY_FEATURES]
    vec += [1.0 if d["sex"] == s else 0.0 for s in SEX_OPTIONS]
    return np.asarray(vec, dtype=np.float32)
