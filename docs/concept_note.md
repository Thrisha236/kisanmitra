# Concept Note: KisanMitra, AI Crop Advisory Assistant

**Project title:** KisanMitra: An ML-Driven Crop Advisory Assistant with LLM Explanations
**Live URL:** (add after AWS deployment)

## Problem statement / objective
Farmers often choose crops by habit, with limited access to guidance on soil nutrients, pH and climate. Raw model outputs are not understandable to them. This project recommends suitable crops from soil and weather data using a trained ML model, and explains the result in simple language (English, Telugu, Hindi) using an LLM.

## Target user and use case
Small and marginal farmers, agricultural extension workers and students. The user enters soil values (N, P, K, pH) and local weather (temperature, humidity, rainfall) and receives the top three crops with confidence and an easy explanation.

## LLM model and API
Google Gemini (`gemini-3.8-flash` (with automatic fallback to other Gemini Flash models)) via the Google AI Studio API with streaming responses. The LLM only explains the ML model's prediction and never chooses the crop.

## Key features
- Crop recommendation using a model trained on the public Crop Recommendation dataset (7 features, 22 crops)
- Model comparison (Logistic Regression, SVM, Random Forest) with cross-validation
- Top-3 crops with confidence and key influencing factors
- Streaming plain-language advice in English, Telugu and Hindi
- Responsive mobile-first web UI
- Dockerized and deployed on AWS with HTTPS; secrets kept in environment variables

## Expected user experience and outcomes
The user fills a short form and in seconds sees recommended crops and a streamed explanation. Expected outcome: more informed crop choices and an accessible demonstration of ML plus LLM for rural use.
