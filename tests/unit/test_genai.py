import unittest

from app.genai import GenAIClient


class TestGenAIClient(unittest.TestCase):
    def test_fallback_enrichment_preserves_number_of_short_sentences(self):
        client = GenAIClient()
        client.enabled = False
        client.model = None

        sentences = ["python", "sql", "nlp"]
        enriched = client.enrich_short_sentences(sentences)

        self.assertEqual(len(enriched), 3)
        for original, candidate in zip(sentences, enriched):
            self.assertIn(original, candidate.lower())
            self.assertGreater(len(candidate.split()), len(original.split()))


if __name__ == "__main__":
    unittest.main()
