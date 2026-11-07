# KisanMitra

ML crop recommendation with LLM explanations (FastAPI backend, Docker/AWS deployment planned last).

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
```

## Steps
1. Download `Crop_recommendation.csv` from Kaggle ("Crop Recommendation Dataset") into `data/`.
2. Train: `python ml/train.py` (saves `models/crop_model.joblib` and `models/metrics.json`).
   Then `python ml/derive_artifacts.py` (saves `models/soil_map.json` and `models/crop_profiles.json`). `models/region_crops.json` is maintained by hand and must be reviewed.
3. Run API: `uvicorn backend.app.main:app --reload`
4. Open http://localhost:8000
5. Log every prompt in `docs/prompt_log.md`.

## Docker
Needs Docker Desktop. The key is passed at run time and is never copied into the image.
```bash
docker build -t kisanmitra .
docker run --rm -p 8000:8000 --env-file .env kisanmitra
```
Then open http://localhost:8000.

## Deploy on Render (free)
1. Push this folder to a GitHub repository (never commit `.env`; it is ignored).
2. On render.com choose **New, then Blueprint**, connect the repository, and Render reads `render.yaml`.
3. When asked, type your Gemini key as `LLM_API_KEY`. It is stored in Render, not in the repository.
4. Wait for the build, then open the `onrender.com` address it gives you and check `/health`.

Notes: the free plan sleeps after 15 minutes without visitors and takes about a minute to wake, so open the site a few minutes before a demo. The app also limits each visitor to 10 AI answers a minute, and all visitors together to 400 an hour, to protect the free Gemini quota.
