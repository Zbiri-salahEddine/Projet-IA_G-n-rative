import unittest

from app.pipeline import build_semantic_inputs, enrich_sentences


class DummyGenAI:
    def __init__(self, responses):
        self.responses = responses

    def enrich_short_sentences(self, sentences):
        return self.responses


class TestSemanticPipeline(unittest.TestCase):
    def test_build_semantic_inputs_covers_main_fields(self):
        responses = {
            "background": "I build dashboards and analytics pipelines.",
            "flagship_project": "I deployed a reporting workflow with Python.",
            "learning_goal": "Become an ML Engineer",
            "long_term_goal": "Lead AI delivery for data products.",
            "current_role": "Data Analyst",
            "education": "Master Data Engineering",
            "industry": "Finance",
            "location": "Paris",
            "career_interests": ["Data Scientist"],
            "selected_competencies": ["Python programming", "Model evaluation"],
            "guided_responses": [
                "Experience with tokenization and text preprocessing: Hands-on projects."
            ],
            "tools": ["Python", "SQL"],
            "methodologies": ["Agile / Scrum"],
            "likert": {"Python": 4},
            "nlp_experience": "POC / prototype only",
            "years_exp": 3,
        }

        sentences = build_semantic_inputs(responses)
        joined = " ".join(sentences)

        self.assertIn("Current role: Data Analyst.", joined)
        self.assertIn("Education: Master Data Engineering.", joined)
        self.assertIn("Industry: Finance.", joined)
        self.assertIn("Target roles: Data Scientist.", joined)
        self.assertIn("Professional experience: 3 years.", joined)
        self.assertIn(
            "Declared competency areas: Python programming, Model evaluation.",
            joined,
        )
        self.assertIn(
            "Experience with tokenization and text preprocessing: Hands-on projects.",
            joined,
        )

    def test_enrich_sentences_falls_back_to_original_when_needed(self):
        genai = DummyGenAI(["undefined", "Expanded sentence."])
        raw_sentences = ["python", "Machine learning"]

        enriched = enrich_sentences(genai, raw_sentences)

        self.assertEqual(enriched[0], "python")
        self.assertEqual(enriched[1], "Expanded sentence.")


if __name__ == "__main__":
    unittest.main()
