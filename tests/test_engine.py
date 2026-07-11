import unittest

from app.engine import PatientFeatures, assess_patient


class AssessmentEngineTests(unittest.TestCase):
    def test_red_flag_overrides_condition_scoring(self) -> None:
        result = assess_patient(PatientFeatures(55, frozenset({"cough", "chest pain"})))
        self.assertEqual(result.urgency, "emergency")
        self.assertIn("chest pain", result.red_flags)
        self.assertEqual(result.possible_conditions, ())

    def test_returns_explainable_ranked_patterns(self) -> None:
        result = assess_patient(
            PatientFeatures(30, frozenset({"sneezing", "itchy eyes", "runny nose"}))
        )
        top = result.possible_conditions[0]
        self.assertEqual(top["name"], "seasonal allergies")
        self.assertEqual(len(top["supporting_symptoms"]), 3)

    def test_persistent_symptoms_raise_urgency(self) -> None:
        result = assess_patient(PatientFeatures(40, frozenset({"cough"}), symptom_days=10))
        self.assertEqual(result.urgency, "prompt clinical review")


if __name__ == "__main__":
    unittest.main()
