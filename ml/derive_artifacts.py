"""Derive the lookup tables the app needs from the training data, so no number is typed in by hand.

Writes, from data/Crop_recommendation.csv:
  models/soil_map.json      soil words (fertility, soil type) -> N, P, K, pH values
  models/crop_profiles.json per-crop 10th / 50th / 90th percentile of every feature

Run from the project root:  python ml/derive_artifacts.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

# Typical pH by soil type, taken as the middle of the range quoted by two Indian education sites. These are
# secondary sources and disagree for red soils, so treat them as approximate and check against NBSS&LUP.
SOIL_TYPES = {
    "black": {"ph_range": [6.5, 8.4]},
    "red": {"ph_range": [5.5, 7.5]},
    "alluvial": {"ph_range": [6.5, 8.4]},
}
PH_SOURCES = [
    "https://edukemy.com/blog/types-of-soil-in-india-indian-geography-notes/",
    "https://anantamias.com/soil-types-of-india/",
]


def main():
    df = pd.read_csv(ROOT / "data" / "Crop_recommendation.csv")

    # Low / medium / high are the centres of the lower, middle and upper third of the training data,
    # so they compare with typical fields in the dataset rather than state an agronomic rating.
    fertility = {
        level: {f: round(float(df[f].quantile(q)), 1) for f in ("N", "P", "K")}
        for level, q in (("low", 1 / 6), ("medium", 1 / 2), ("high", 5 / 6))
    }
    soil_types = {
        name: {"ph": round(sum(v["ph_range"]) / 2, 1), "ph_range": v["ph_range"]} for name, v in SOIL_TYPES.items()
    }
    soil_map = {
        "fertility": fertility,
        "soil_types": soil_types,
        "unknown": {"ph": round(float(df["ph"].median()), 1)},
        "notes": "Fertility = centres of the lower/middle/upper third of data/Crop_recommendation.csv. "
        "pH = middle of the quoted range for the soil type (secondary sources). 'unknown' uses the dataset median.",
        "sources": PH_SOURCES,
    }
    (ROOT / "models" / "soil_map.json").write_text(json.dumps(soil_map, indent=2))

    profiles = {
        crop: {
            f: [round(float(g[f].quantile(q)), 1) for q in (0.1, 0.5, 0.9)] for f in FEATURES
        }
        for crop, g in df.groupby("label")
    }
    (ROOT / "models" / "crop_profiles.json").write_text(json.dumps(profiles, indent=2))
    print("fertility:", json.dumps(fertility))
    print("soil types:", json.dumps(soil_types), "| unknown pH:", soil_map["unknown"]["ph"])
    print("crops profiled:", len(profiles))


if __name__ == "__main__":
    main()
