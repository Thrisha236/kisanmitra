# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Small and marginal farmers using a phone, often in the field on mid-range devices. They are more comfortable in Telugu or Hindi than English and may read slowly. Secondary audiences named in the concept note: agricultural extension workers and students. The IBM internship demo audience is also a viewer, but the farmer on a phone is the primary user.

## Product Purpose
Recommends suitable crops from soil values (N, P, K, pH) and local weather (temperature, humidity, rainfall), then explains the result in plain language. Farmers often choose crops by habit with little guidance on soil nutrients, pH and climate, and raw model output is not understandable to them. Success is a more informed crop choice, delivered in seconds.

## Positioning
A trained ML model decides the crop; an LLM only explains that decision in the farmer's own language. The explanation is streamed, available in three languages, and can be read aloud.

## Operating Context
- Mobile-first single page served by FastAPI at `/`.
- Flow: place, season and water (weather is fetched from Open-Meteo), soil described in words (exact test values optional), then results with Check my crop, WhatsApp share and follow-up questions.
- Results show the best crop with a word (good fit / maybe / not sure) and streamed advice. Percentages, feature importance and assumptions sit under Details.
- Crops shown are limited to a starter list for Telangana and Andhra Pradesh (models/region_crops.json, not verified).
- Model: trained on the public Kaggle Crop Recommendation dataset (7 features, 22 crops); Random Forest, SVM and Logistic Regression were compared with cross-validation.
- Explanations come from Google Gemini Flash models with automatic fallback.
- Dockerized, with AWS/HTTPS deployment planned. Secrets stay in environment variables.

## Capabilities and Constraints
- The LLM never chooses the crop. The ML model does.
- English, Telugu and Hindi are equally first-class. Telugu is the current default (`lang="te"`).
- A voice read-aloud ("listen") option must remain.
- Status: internship demo, not a real field rollout. Offline and low-bandwidth behavior is undecided.
- The 3D plant was removed on 2026-11-07 at the owner's request. Three looks were tried the same day and rejected by the owner (misty "Moss Island", then an indigo Telugu handloom ikat world); the current look is a MotionSites hero (full-screen glasshouse video, frosted search card, pill language switch) from a prompt the owner pasted (see DESIGN.md). Keep it light for phones: the 17.6 MB video loads only on wide, fast connections and phones get the poster still. Keep the single plain HTML file. The dark theme was removed.

## Brand Commitments
Name: KisanMitra ("farmer's friend"). Mark: a black diamond outline with a solid inner diamond, drawn as inline SVG in the nav. Palette: ink and white with the jungle video supplying colour; green, turmeric and red appear only on verdict chips. The owner rejected a green leaf look, a pale misty look and an indigo handloom look. The video and poster belong to MotionSites and are hotlinked.

## Evidence on Hand
- Model metrics: `models/metrics.json`.
- Evaluation figures: `docs/figures/`.
- Sample outputs: `docs/sample_outputs.txt`.
- Concept note: `docs/concept_note.md`.
- No farmer testimonials, field trials or user research exist. Do not fabricate them.

## Product Principles
- The ML model decides; the LLM only explains. Never blur that line in copy or UI.
- Language is not a setting. Every screen must work fully in Telugu, Hindi and English.
- Design for a farmer on a phone first: large touch targets, plain words, quick results.
- Show confidence honestly. These are recommendations, not guarantees.
- Audio is an equal route to the advice, not an extra.

## Accessibility & Inclusion
Users may have low literacy, read slowly, or speak only a regional language. Text must stay legible in Telugu and Devanagari scripts, touch targets must be generous, and reduced-motion preferences must be respected.
