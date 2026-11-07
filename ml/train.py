"""Train and compare crop recommendation models.

Expects data/Crop_recommendation.csv (Kaggle: "Crop Recommendation Dataset")
with columns N, P, K, temperature, humidity, ph, rainfall, label.

Run from the project root:  python ml/train.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "Crop_recommendation.csv"
MODELS = ROOT / "models"
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def main():
    df = pd.read_csv(DATA)
    X, y = df[FEATURES], df["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    candidates = {
        "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "svm": make_pipeline(StandardScaler(), SVC(probability=True)),
        "random_forest": RandomForestClassifier(n_estimators=300, random_state=42),
    }

    results = {}
    for name, model in candidates.items():
        cv = cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy")
        model.fit(X_train, y_train)
        test_acc = model.score(X_test, y_test)
        results[name] = {"cv_mean": round(cv.mean(), 4), "cv_std": round(cv.std(), 4), "test_acc": round(test_acc, 4)}
        print(f"{name}: cv={cv.mean():.4f}+/-{cv.std():.4f} test={test_acc:.4f}")

    best = max(results, key=lambda n: results[n]["cv_mean"])
    print(f"\nBest model: {best}")
    print(classification_report(y_test, candidates[best].predict(X_test)))

    MODELS.mkdir(exist_ok=True)
    joblib.dump(candidates[best], MODELS / "crop_model.joblib")
    (MODELS / "metrics.json").write_text(json.dumps({"best": best, "results": results}, indent=2))


if __name__ == "__main__":
    main()
