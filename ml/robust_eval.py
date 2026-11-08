"""Does the crop model survive realistic input errors, and are its confidence numbers honest?

The Kaggle data is clean, but the app feeds the model estimated weather (a seasonal average) and farmer-chosen soil
words. This script simulates those errors on the held-out test set and compares:
  - rf_clean      : the original Random Forest (trained on clean rows)
  - rf_noise      : the same forest trained on clean rows plus noisy copies
  - rf_noise_cal  : rf_noise followed by sigmoid calibration fitted on noisy validation rows
It reports accuracy, top-3 accuracy, Brier score and expected calibration error (ECE, on the top choice).
Run from the project root:  python ml/robust_eval.py [--save]   (--save writes the winner to models/)
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
RANGES = {f: None for f in FEATURES}
# Typical size (1 standard deviation) of the error between what the app feeds the model and the true field value.
NOISE = {"N": 0.25, "P": 0.25, "K": 0.25, "ph": 0.4, "temperature": 2.0, "humidity": 8.0, "rainfall": 0.30}
RELATIVE = {"N", "P", "K", "rainfall"}  # these errors scale with the value; the rest are absolute


def add_noise(X: pd.DataFrame, rng, scale=1.0) -> pd.DataFrame:
    out = X.copy()
    for f in FEATURES:
        s = NOISE[f] * scale
        out[f] = X[f] * (1 + rng.normal(0, s, len(X))) if f in RELATIVE else X[f] + rng.normal(0, s, len(X))
        out[f] = out[f].clip(RANGES[f][0], RANGES[f][1])  # stay inside the range the app itself clamps to
    return out


def metrics(model, X, y, classes):
    P = model.predict_proba(X)
    yv, classes = np.asarray(y, dtype=object), np.asarray(classes, dtype=object)
    pred = classes[P.argmax(1)]
    onehot = (yv[:, None] == classes[None, :]).astype(float)
    conf, hit = P.max(1), (pred == yv)
    bins = np.linspace(0, 1, 11)
    ece = sum(abs(hit[m].mean() - conf[m].mean()) * m.mean()
              for lo, hi in zip(bins[:-1], bins[1:]) if (m := (conf > lo) & (conf <= hi)).any())
    top3 = np.mean([yv[i] in classes[np.argsort(P[i])[-3:]] for i in range(len(yv))])
    return {"accuracy": round(float(hit.mean()), 4), "top3": round(float(top3), 4),
            "brier": round(float(((P - onehot) ** 2).sum(1).mean()), 4), "ece": round(float(ece), 4),
            "mean_confidence": round(float(conf.mean()), 3)}


def main():
    df = pd.read_csv(ROOT / "data" / "Crop_recommendation.csv")
    for f in FEATURES:
        RANGES[f] = (df[f].min(), df[f].max())
    X, y = df[FEATURES], df["label"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    X_fit, X_val, y_fit, y_val = train_test_split(X_tr, y_tr, test_size=0.25, stratify=y_tr, random_state=1)
    rng = np.random.default_rng(7)

    def augmented(Xa, ya, copies=4):
        Xs = [Xa] + [add_noise(Xa, rng) for _ in range(copies)]
        return pd.concat(Xs, ignore_index=True), pd.concat([ya] * (copies + 1), ignore_index=True)

    rf_clean = RandomForestClassifier(n_estimators=300, random_state=42).fit(X_fit, y_fit)
    Xa, ya = augmented(X_fit, y_fit)
    rf_noise = RandomForestClassifier(n_estimators=150, min_samples_leaf=10, random_state=42, n_jobs=-1).fit(Xa, ya)
    Xv, yv = add_noise(X_val, rng), y_val
    rf_noise_cal = CalibratedClassifierCV(FrozenEstimator(rf_noise), method="sigmoid").fit(Xv, yv)

    classes = rf_clean.classes_
    tests = {"clean test": X_te, "noisy test": add_noise(X_te, np.random.default_rng(99)),
             "very noisy test (2x)": add_noise(X_te, np.random.default_rng(100), scale=2.0)}
    models = {"rf_clean": rf_clean, "rf_noise": rf_noise, "rf_noise_cal": rf_noise_cal}
    report = {m: {t: metrics(mod, Xt, y_te, classes) for t, Xt in tests.items()} for m, mod in models.items()}
    for t in tests:
        print(f"\n{t}")
        for m in models:
            print(f"  {m:13s}", report[m][t])

    if "--save" in sys.argv:
        # Ship the noise-trained forest (calibration did not help consistently, see the report), fitted on every
        # training row; the test rows stay untouched.
        Xa, ya = augmented(X_tr, y_tr)
        final = RandomForestClassifier(n_estimators=150, min_samples_leaf=10, random_state=42, n_jobs=-1).fit(Xa, ya)
        final.set_params(n_jobs=1)  # saved with one worker: predictions are single rows
        joblib.dump(final, ROOT / "models" / "crop_model.joblib")
        (ROOT / "models" / "robustness.json").write_text(json.dumps(
            {"noise_sd": NOISE, "note": "relative for N,P,K,rainfall; absolute for the rest", "report": report}, indent=2))
        print("saved rf_noise to models/crop_model.joblib")


if __name__ == "__main__":
    main()
