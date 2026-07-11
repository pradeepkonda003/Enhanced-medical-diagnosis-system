from __future__ import annotations

from dataclasses import dataclass


DISCLAIMER = (
    "Educational decision support only. This system does not diagnose disease or replace "
    "evaluation by a qualified healthcare professional."
)


@dataclass(frozen=True)
class PatientFeatures:
    age: int
    symptoms: frozenset[str]
    temperature_c: float | None = None
    heart_rate_bpm: int | None = None
    oxygen_saturation_pct: float | None = None
    symptom_days: int = 1


@dataclass(frozen=True)
class Assessment:
    urgency: str
    possible_conditions: tuple[dict[str, object], ...]
    red_flags: tuple[str, ...]
    next_steps: tuple[str, ...]
    disclaimer: str = DISCLAIMER


CONDITION_RULES: dict[str, dict[str, object]] = {
    "viral respiratory infection": {
        "symptoms": {"cough": 2, "fever": 2, "fatigue": 1, "sore throat": 1},
        "advice": "Consider clinician review if symptoms persist or worsen.",
    },
    "seasonal allergies": {
        "symptoms": {"sneezing": 2, "itchy eyes": 2, "runny nose": 2, "cough": 0.5},
        "advice": "Discuss symptom management with a pharmacist or clinician.",
    },
    "gastroenteritis": {
        "symptoms": {"nausea": 1.5, "vomiting": 2, "diarrhea": 2, "abdominal pain": 1},
        "advice": "Monitor hydration and seek care if unable to retain fluids.",
    },
    "migraine pattern": {
        "symptoms": {"headache": 2, "light sensitivity": 2, "nausea": 1, "aura": 2},
        "advice": "A clinician can evaluate recurrent or changing headache patterns.",
    },
}


def _red_flags(patient: PatientFeatures) -> list[str]:
    flags: list[str] = []
    symptoms = patient.symptoms
    if "chest pain" in symptoms:
        flags.append("chest pain")
    if "severe shortness of breath" in symptoms:
        flags.append("severe shortness of breath")
    if "confusion" in symptoms or "fainting" in symptoms:
        flags.append("altered consciousness")
    if patient.oxygen_saturation_pct is not None and patient.oxygen_saturation_pct < 92:
        flags.append("oxygen saturation below 92%")
    if patient.heart_rate_bpm is not None and patient.heart_rate_bpm > 130:
        flags.append("very high heart rate")
    if patient.temperature_c is not None and patient.temperature_c >= 40:
        flags.append("temperature at or above 40 C")
    return flags


def assess_patient(patient: PatientFeatures) -> Assessment:
    if not 0 <= patient.age <= 120:
        raise ValueError("age must be between 0 and 120")
    if not patient.symptoms:
        raise ValueError("at least one symptom is required")

    flags = _red_flags(patient)
    if flags:
        return Assessment(
            urgency="emergency",
            possible_conditions=(),
            red_flags=tuple(flags),
            next_steps=(
                "Seek emergency medical care now or call local emergency services.",
                "Do not rely on this software to determine the cause.",
            ),
        )

    candidates: list[dict[str, object]] = []
    for name, rule in CONDITION_RULES.items():
        weights = rule["symptoms"]
        assert isinstance(weights, dict)
        matched = sorted(patient.symptoms.intersection(weights))
        score = sum(float(weights[symptom]) for symptom in matched)
        maximum = sum(float(value) for value in weights.values())
        if score:
            candidates.append(
                {
                    "name": name,
                    "match_score": round(score / maximum, 3),
                    "supporting_symptoms": matched,
                    "guidance": rule["advice"],
                }
            )
    candidates.sort(key=lambda item: float(item["match_score"]), reverse=True)

    elevated = (
        (patient.temperature_c is not None and patient.temperature_c >= 39)
        or patient.symptom_days >= 7
        or patient.age < 2
        or patient.age >= 75
    )
    urgency = "prompt clinical review" if elevated else "routine/self-care review"
    next_steps = (
        "Contact a healthcare professional for a complete evaluation.",
        "Monitor symptoms and vital signs; seek urgent care for new red flags.",
    )
    return Assessment(urgency, tuple(candidates[:3]), (), next_steps)
