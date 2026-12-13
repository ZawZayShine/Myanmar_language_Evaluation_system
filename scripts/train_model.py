from pathlib import Path
import numpy as np, pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "training_dataset.csv"
MODEL = ROOT / "models" / "level_classifier.pkl"
FEATURES = ["Grammar", "Tense", "Spelling", "Proverbs", "Reading"]

def level_for(avg):
    if avg < 40: return "Beginner"
    if avg < 55: return "Elementary"
    if avg < 70: return "Intermediate"
    if avg < 85: return "Upper-Intermediate"
    return "Advanced"

def main():
    rng = np.random.default_rng(42)
    # Synthetic demonstration data; replace with consented, expert-labelled learner results for production.
    rows = []
    for _ in range(2500):
        ability = rng.uniform(10, 100)
        vals = np.clip(rng.normal(ability, 13, 5), 0, 100).round(1)
        avg = float(vals.mean())
        rows.append([*vals, level_for(avg)])
    df = pd.DataFrame(rows, columns=FEATURES + ["level"])
    DATA.parent.mkdir(exist_ok=True); MODEL.parent.mkdir(exist_ok=True)
    df.to_csv(DATA, index=False)
    X, y = df[FEATURES], df["level"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
    model = Pipeline([("imputer", SimpleImputer(strategy="median")),
                      ("classifier", RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced"))])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    joblib.dump(model, MODEL)
    report = classification_report(y_test, pred, zero_division=0)
    (ROOT/"models"/"evaluation.txt").write_text(
        f"Holdout accuracy: {accuracy_score(y_test, pred):.4f}\n\n{report}\n"
        "WARNING: Evaluation uses synthetic generated data, not real learner responses.\n", encoding="utf-8")
    print(f"Saved model: {MODEL}")
    print(f"Holdout accuracy (synthetic data): {accuracy_score(y_test, pred):.4f}")
if __name__ == "__main__": main()
