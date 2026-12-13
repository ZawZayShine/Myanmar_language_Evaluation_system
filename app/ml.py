from pathlib import Path
import joblib
# import numpy as np
import pandas as pd

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "level_classifier.pkl"
FEATURES = ["Grammar", "Tense", "Spelling", "Proverbs", "Reading"]

def predict_level(scores):
    # Use the persisted trained model when available; deterministic fallback otherwise.
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        row = pd.DataFrame([[float(scores.get(k, 0)) for k in FEATURES]], columns=FEATURES)
        return str(model.predict(row)[0])
    avg = sum(float(scores.get(k, 0)) for k in FEATURES) / len(FEATURES)
    return "Advanced" if avg >= 85 else "Upper-Intermediate" if avg >= 70 else "Intermediate" if avg >= 50 else "Beginner"


# def predict_level(scores):
#     avg = sum(
#         float(scores.get(k, 0))
#         for k in FEATURES
#     ) / len(FEATURES)

#     return (
#         "Advanced" if avg >= 85
#         else "Upper-Intermediate" if avg >= 70
#         else "Intermediate" if avg >= 50
#         else "Beginner"
#     )