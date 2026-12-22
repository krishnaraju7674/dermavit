"""Synthetic data generator.

The project works end-to-end without a real dataset: this module fabricates simple
lesion images and disease-conditioned clinical records so that the pipeline can be
trained, demonstrated and tested. It is NOT medical data - replace it with a real,
ethically sourced dataset for any serious use (see README).
"""
import numpy as np
import cv2

from .clinical import encode
from .constants import BINARY_FEATURES, DISEASES, SEVERITIES

# P(symptom | disease)
_P = {
    #               fever itch pain lymph head musc fatig cough palms mouth contact travel immuno
    "Monkeypox":              [.85, .30, .70, .85, .60, .65, .70, .10, .45, .25, .70, .45, .15],
    "Chickenpox":             [.75, .90, .25, .15, .45, .35, .55, .15, .05, .15, .60, .10, .08],
    "Measles":                [.95, .20, .10, .30, .50, .45, .65, .90, .03, .20, .55, .35, .08],
    "Cowpox":                 [.35, .30, .75, .45, .25, .20, .30, .05, .05, .02, .75, .05, .05],
    "Hand-Foot-Mouth Disease": [.70, .20, .55, .10, .35, .25, .50, .20, .85, .90, .60, .05, .05],
    "Ringworm (Tinea)":       [.05, .90, .05, .02, .02, .02, .05, .01, .05, .01, .40, .05, .05],
    "Impetigo":               [.20, .55, .35, .25, .05, .05, .20, .03, .03, .08, .55, .03, .08],
    "Scabies":                [.03, .98, .08, .05, .02, .02, .20, .01, .15, .01, .65, .08, .06],
}
_AGE = {"Monkeypox": 32, "Chickenpox": 14, "Measles": 12, "Cowpox": 35, "Hand-Foot-Mouth Disease": 5,
        "Ringworm (Tinea)": 25, "Impetigo": 8, "Scabies": 22}
_LESIONS = {"Monkeypox": 25, "Chickenpox": 150, "Measles": 120, "Cowpox": 4, "Hand-Foot-Mouth Disease": 20,
            "Ringworm (Tinea)": 3, "Impetigo": 8, "Scabies": 40}
_SEV_MULT = [0.5, 1.0, 1.8]


def sample_clinical(disease: str, severity: int, rng: np.random.Generator) -> dict:
    p = _P[disease]
    d = {}
    for f, pr in zip(BINARY_FEATURES, p):
        pr = min(0.98, pr * (1.0 + 0.15 * (severity - 1)))
        d[f["name"]] = int(rng.random() < pr)
    d["age"] = float(np.clip(rng.normal(_AGE[disease], 10), 0, 95))
    d["sex"] = str(rng.choice(["male", "female", "other"], p=[0.48, 0.48, 0.04]))
    d["lesion_count"] = float(np.clip(rng.normal(_LESIONS[disease] * _SEV_MULT[severity], 6 + 3 * severity), 1, 300))
    d["lesion_duration_days"] = float(np.clip(rng.normal(4 + 3 * severity, 2), 1, 40))
    base = 36.8 + (1.6 if d["fever"] else 0) + 0.6 * severity * d["fever"]
    d["temperature_c"] = float(np.clip(rng.normal(base, 0.3), 35.5, 41))
    if severity == 2 and rng.random() < 0.3:
        d["immunocompromised"] = 1
    return d


def make_image(disease: str, severity: int, rng: np.random.Generator, size: int = 112) -> np.ndarray:
    """Draws a crude skin patch with disease-specific lesion appearance. Returns RGB uint8."""
    tone = rng.integers(150, 225, 3) * np.array([1.0, 0.82, 0.70]) + rng.normal(0, 6, 3)
    img = np.ones((size, size, 3), np.float32) * np.clip(tone, 0, 255)
    img += cv2.GaussianBlur(rng.normal(0, 10, (size, size, 3)).astype(np.float32), (0, 0), 6)
    n = int((4 + 6 * (severity + 1)) * (1.5 if disease in ("Chickenpox", "Measles", "Scabies") else 1))
    for _ in range(n):
        c = (int(rng.integers(6, size - 6)), int(rng.integers(6, size - 6)))
        r = int(rng.integers(2, 5)) + severity
        if disease == "Monkeypox":
            cv2.circle(img, c, r + 2, (170, 60, 50), -1); cv2.circle(img, c, r, (235, 215, 190), -1)
            cv2.circle(img, c, 1, (120, 60, 60), -1)
        elif disease == "Chickenpox":
            cv2.circle(img, c, r + 1, (215, 90, 90), -1); cv2.circle(img, c, max(1, r - 1), (250, 235, 230), -1)
        elif disease == "Measles":
            cv2.ellipse(img, c, (r + 3, r + 2), int(rng.integers(0, 180)), 0, 360, (200, 60, 60), -1)
        elif disease == "Cowpox":
            cv2.circle(img, c, r + 5, (130, 40, 40), -1); cv2.circle(img, c, r + 1, (60, 35, 35), -1)
        elif disease == "Hand-Foot-Mouth Disease":
            cv2.ellipse(img, c, (r + 3, r), int(rng.integers(0, 180)), 0, 360, (225, 110, 110), -1)
            cv2.ellipse(img, c, (r + 1, r - 1), int(rng.integers(0, 180)), 0, 360, (245, 225, 225), -1)
        elif disease == "Ringworm (Tinea)":
            cv2.circle(img, c, r * 4 + 4, (200, 80, 70), 3); cv2.circle(img, c, r * 3, (215, 150, 130), -1)
        elif disease == "Impetigo":
            cv2.circle(img, c, r + 3, (205, 160, 70), -1); cv2.circle(img, c, r, (235, 200, 110), -1)
        elif disease == "Scabies":
            cv2.circle(img, c, 2, (190, 70, 70), -1)
            e = (c[0] + int(rng.integers(-9, 9)), c[1] + int(rng.integers(-9, 9)))
            cv2.line(img, c, e, (170, 130, 110), 1)
    img = cv2.GaussianBlur(img, (0, 0), 0.8) + rng.normal(0, 3, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def sample_background(n: int = 30, seed: int = 0) -> np.ndarray:
    """Encoded reference population used by SHAP as the baseline distribution."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        dz = DISEASES[int(rng.integers(len(DISEASES)))]
        rows.append(encode(sample_clinical(dz, int(rng.integers(3)), rng)))
    return np.stack(rows)


def generate_records(n_per_class: int, size: int, seed: int = 42):
    """Yield (rgb_uint8, clinical_dict, disease_idx, severity_idx)."""
    rng = np.random.default_rng(seed)
    for di, dz in enumerate(DISEASES):
        for _ in range(n_per_class):
            sev = int(rng.choice(len(SEVERITIES), p=[0.4, 0.38, 0.22]))
            yield make_image(dz, sev, rng, size), sample_clinical(dz, sev, rng), di, sev
