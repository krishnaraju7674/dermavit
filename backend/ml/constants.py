"""Shared constants: disease classes, severity levels and clinical feature schema."""

DISEASES = [
    "Monkeypox",
    "Chickenpox",
    "Measles",
    "Cowpox",
    "Hand-Foot-Mouth Disease",
    "Ringworm (Tinea)",
    "Impetigo",
    "Scabies",
]

SEVERITIES = ["Mild", "Moderate", "Severe"]

# Continuous / count features (min-max scaled in clinical.encode)
NUMERIC_FEATURES = [
    {"name": "age", "label": "Age", "unit": "years", "min": 0, "max": 100, "default": 30},
    {"name": "lesion_duration_days", "label": "Lesion duration", "unit": "days", "min": 0, "max": 60, "default": 4},
    {"name": "temperature_c", "label": "Body temperature", "unit": "°C", "min": 35, "max": 41, "default": 37},
    {"name": "lesion_count", "label": "Approx. lesion count", "unit": "", "min": 0, "max": 300, "default": 10},
]

BINARY_FEATURES = [
    {"name": "fever", "label": "Fever"},
    {"name": "itching", "label": "Itching"},
    {"name": "pain", "label": "Painful lesions"},
    {"name": "swollen_lymph_nodes", "label": "Swollen lymph nodes"},
    {"name": "headache", "label": "Headache"},
    {"name": "muscle_aches", "label": "Muscle aches"},
    {"name": "fatigue", "label": "Fatigue"},
    {"name": "cough_or_runny_nose", "label": "Cough / runny nose"},
    {"name": "rash_on_palms_soles", "label": "Rash on palms / soles"},
    {"name": "mouth_sores", "label": "Mouth sores"},
    {"name": "contact_with_infected", "label": "Contact with infected person/animal"},
    {"name": "recent_travel", "label": "Recent travel"},
    {"name": "immunocompromised", "label": "Immunocompromised"},
]

SEX_OPTIONS = ["male", "female", "other"]
