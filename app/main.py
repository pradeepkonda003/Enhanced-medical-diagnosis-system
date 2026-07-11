from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.engine import PatientFeatures, assess_patient

app = FastAPI(title="Enhanced Medical Diagnosis Support System", version="1.0.0")


class AssessmentRequest(BaseModel):
    age: int = Field(ge=0, le=120)
    symptoms: list[str] = Field(min_length=1, max_length=30)
    temperature_c: float | None = Field(default=None, ge=30, le=45)
    heart_rate_bpm: int | None = Field(default=None, ge=20, le=250)
    oxygen_saturation_pct: float | None = Field(default=None, ge=50, le=100)
    symptom_days: int = Field(default=1, ge=0, le=365)

    @field_validator("symptoms")
    @classmethod
    def normalize_symptoms(cls, values: list[str]) -> list[str]:
        normalized = sorted({value.strip().lower() for value in values if value.strip()})
        if not normalized:
            raise ValueError("at least one non-empty symptom is required")
        return normalized


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/assess")
def assess(request: AssessmentRequest) -> dict[str, object]:
    try:
        result = assess_patient(
            PatientFeatures(
                age=request.age,
                symptoms=frozenset(request.symptoms),
                temperature_c=request.temperature_c,
                heart_rate_bpm=request.heart_rate_bpm,
                oxygen_saturation_pct=request.oxygen_saturation_pct,
                symptom_days=request.symptom_days,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "urgency": result.urgency,
        "possible_conditions": result.possible_conditions,
        "red_flags": result.red_flags,
        "next_steps": result.next_steps,
        "disclaimer": result.disclaimer,
        "model": "explainable-rules-v1",
    }
