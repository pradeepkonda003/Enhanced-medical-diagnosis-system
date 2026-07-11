# Enhanced Medical Diagnosis Support System

An explainable educational decision-support API that recognizes symptom patterns, screens
for urgent red flags, and returns transparent next-step guidance.

> **Safety notice:** This project does not diagnose disease, provide treatment, or replace a
> qualified healthcare professional. If someone may be experiencing an emergency, contact
> local emergency services immediately.

## Highlights

- Safety-first red-flag screening before condition pattern scoring
- Explainable results showing the symptoms supporting each match
- Validated FastAPI request models and interactive OpenAPI docs
- No patient records, accounts, or persistent personal data
- Unit tests, Docker packaging, and GitHub Actions CI

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` or submit an educational example:

```bash
curl -X POST http://localhost:8000/assess \
  -H 'Content-Type: application/json' \
  -d '{"age":30,"symptoms":["sneezing","itchy eyes","runny nose"],"symptom_days":3}'
```

## Decision flow

`Validated input -> Emergency red flags -> Pattern scoring -> Ranked evidence -> Next steps`

The engine uses inspectable rules rather than presenting opaque output as a clinical fact.
Any real-world clinical use would require expert governance, representative validation data,
privacy controls, regulatory review, bias analysis, monitoring, and human oversight.

## Test

```bash
python -m unittest discover -s tests -v
```
