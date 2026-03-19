import unittest
from unittest.mock import MagicMock, patch

from app.engine import Block, Competency, SemanticEngine

class TestSemanticEngine(unittest.TestCase):
    def setUp(self):
        self.mock_model = MagicMock()
        self.mock_model.encode.side_effect = self._mock_encode
        self.load_model_patcher = patch.object(
            SemanticEngine, "_load_model", return_value=self.mock_model
        )
        self.load_model_patcher.start()

        self.engine = SemanticEngine(model_name="dummy-model")
        self.engine.blocks = [
            Block(
                id="B1", 
                name="Test Block", 
                description="Desc", 
                weight=1.0, 
                competencies=[
                    Competency("C1", "Comp1", "D1", "B1", ["k1"]),
                    Competency("C2", "Comp2", "D2", "B1", ["k2"]),
                ]
            )
        ]
        self.engine.competency_lookup = {
            c.id: c for b in self.engine.blocks for c in b.competencies
        }
    
    def tearDown(self):
        self.load_model_patcher.stop()

    def _mock_encode(self, texts, **kwargs):
        import torch
        t = torch.zeros(len(texts), 384)
        if len(texts) == 1:
            t[0, 0] = 1.0
        elif len(texts) == 2:
            t[0, 0] = 1.0
            t[1, 1] = 1.0
        return t

    def test_encode_empty(self):
        self.assertIsNone(self.engine.encode([]))
        self.assertIsNone(self.engine.encode(["", "   "]))

    def test_analyze_structure(self):
        self.engine.jobs = []
        result = self.engine.analyze(["My test sentence"])

        self.assertIn("coverage_score", result)
        self.assertIn("coverage_band", result)
        self.assertIn("blocks", result)
        self.assertIn("jobs", result)
        self.assertIn("competency_evidence", result)

        b1 = result["blocks"][0]
        self.assertAlmostEqual(b1["score"], 0.5)
        self.assertEqual(result["coverage_band"], "medium")
        self.assertEqual(b1["strengths"][0]["evidence_sentence"], "My test sentence")


if __name__ == "__main__":
    unittest.main()
