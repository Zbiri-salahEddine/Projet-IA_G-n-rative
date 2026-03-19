#!/usr/bin/env python
"""Smoke test for the FastAPI application without starting a blocking server."""
from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import api  # noqa: E402
from app.engine import Block, Competency, JobProfile  # noqa: E402
from app.pipeline import SemanticPipelineResult  # noqa: E402


class DummyModel:
    def encode(self, text):
        return [1.0, 0.0]

    def similarity(self, emb1, emb2):
        return [[0.84]]


class DummyEngine:
    def __init__(self) -> None:
        self.model = DummyModel()
        self.blocks = [
            Block(
                id="B1",
                name="Data Analysis",
                description="Prepare and analyze data.",
                weight=1.0,
                competencies=[
                    Competency(
                        id="C01",
                        name="Python programming",
                        description="Build analysis scripts.",
                        block_id="B1",
                        keywords=["python", "pandas"],
                    )
                ],
            )
        ]
        self.jobs = [
            JobProfile(
                id="J01",
                title="Data Analyst",
                summary="Analyze data and communicate insights.",
                required_competencies=["C01"],
            ),
            JobProfile(
                id="J02",
                title="Machine Learning Engineer",
                summary="Build and deploy ML systems.",
                required_competencies=["C01"],
            ),
            JobProfile(
                id="J03",
                title="NLP Engineer",
                summary="Design NLP and LLM pipelines.",
                required_competencies=["C01"],
            ),
        ]


class DummyGenAI:
    enabled = False

    def enrich_short_sentences(self, sentences):
        return sentences


def fake_pipeline(*_args, **_kwargs) -> SemanticPipelineResult:
    return SemanticPipelineResult(
        user_sentences=["Current role: Data Analyst.", "Professional experience: 3 years."],
        raw_sentences=["Data Analyst", "3 years"],
        analysis={
            "coverage_score": 0.72,
            "coverage_band": "strong",
            "blocks": [
                {
                    "id": "B1",
                    "name": "Data Analysis",
                    "description": "Prepare and analyze data.",
                    "score": 0.72,
                    "weight": 1.0,
                    "strengths": [
                        {
                            "id": "C01",
                            "name": "Python programming",
                            "block": "Data Analysis",
                            "score": 0.81,
                            "evidence_sentence": "Current role: Data Analyst.",
                            "evidence_index": 0,
                        }
                    ],
                    "gaps": [],
                }
            ],
            "jobs": [
                {
                    "id": "J01",
                    "title": "Data Analyst",
                    "summary": "Analyze data and communicate insights.",
                    "score": 0.82,
                    "matched_competencies": [
                        {
                            "id": "C01",
                            "name": "Python programming",
                            "score": 0.81,
                            "evidence_sentence": "Current role: Data Analyst.",
                        }
                    ],
                    "gap_competencies": [],
                    "explanation": "Data Analyst is mainly supported by Python programming.",
                },
                {
                    "id": "J02",
                    "title": "Machine Learning Engineer",
                    "summary": "Build and deploy ML systems.",
                    "score": 0.68,
                    "matched_competencies": [],
                    "gap_competencies": [],
                    "explanation": "Machine Learning Engineer is proposed from the overall weighted semantic coverage.",
                },
                {
                    "id": "J03",
                    "title": "NLP Engineer",
                    "summary": "Design NLP and LLM pipelines.",
                    "score": 0.61,
                    "matched_competencies": [],
                    "gap_competencies": [],
                    "explanation": "NLP Engineer is proposed from the overall weighted semantic coverage.",
                },
            ],
            "skills_to_improve": [
                {
                    "id": "C02",
                    "name": "Model evaluation",
                    "block": "Machine Learning",
                    "score": 0.33,
                    "evidence_sentence": "Professional experience: 3 years.",
                    "evidence_index": 1,
                }
            ],
            "strengths": [
                {
                    "id": "C01",
                    "name": "Python programming",
                    "block": "Data Analysis",
                    "score": 0.81,
                    "evidence_sentence": "Current role: Data Analyst.",
                    "evidence_index": 0,
                }
            ],
            "competency_evidence": [
                {
                    "id": "C01",
                    "name": "Python programming",
                    "block": "Data Analysis",
                    "score": 0.81,
                    "evidence_sentence": "Current role: Data Analyst.",
                    "evidence_index": 0,
                },
                {
                    "id": "C02",
                    "name": "Model evaluation",
                    "block": "Machine Learning",
                    "score": 0.33,
                    "evidence_sentence": "Professional experience: 3 years.",
                    "evidence_index": 1,
                },
            ],
        },
        weak_blocks=[],
        rag_context={"coverage_score": 0.72, "coverage_band": "strong"},
        plan_text="1. Review statistics. 2. Build a project. 3. Validate progress monthly.",
        bio_text="Data professional with strong Python skills and a clear path toward advanced AI roles.",
    )


def main() -> int:
    api.init_models = lambda: None
    api.engine = DummyEngine()
    api.genai_client = DummyGenAI()
    api.run_semantic_pipeline = fake_pipeline
    api.append_json_list = lambda *_args, **_kwargs: None

    client = TestClient(api.app)

    print("[TEST] GET /")
    response = client.get("/")
    assert response.status_code == 200

    print("[TEST] GET /health")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    print("[TEST] GET /blocks")
    response = client.get("/blocks")
    assert response.status_code == 200
    assert len(response.json()) == 1

    print("[TEST] GET /job-profiles")
    response = client.get("/job-profiles")
    assert response.status_code == 200
    assert len(response.json()) == 3

    print("[TEST] POST /semantic-similarity")
    response = client.post(
        "/semantic-similarity",
        json={"text1": "python data analysis", "text2": "python analytics"},
    )
    assert response.status_code == 200
    assert response.json()["similarity_score"] == 0.84

    print("[TEST] POST /analyze")
    response = client.post(
        "/analyze",
        json={
            "name": "Sophie Martin",
            "experience_years": 3,
            "current_role": "Data Analyst",
            "background": "I clean data and build dashboards.",
            "flagship_project": "I automated analytics workflows with Python.",
            "learning_goal": "Move toward ML engineering.",
            "tools": ["Python", "SQL"],
            "methodologies": ["Agile / Scrum"],
            "target_roles": ["Data Analyst", "Machine Learning Engineer"],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["coverage_score"] == 0.72
    assert payload["coverage_band"] == "strong"
    assert len(payload["top_matching_jobs"]) == 3
    assert payload["top_matching_jobs"][0]["title"] == "Data Analyst"
    assert payload["retrieval_evidence"][0]["name"] == "Python programming"

    print("[TEST] POST /enrich")
    response = client.post("/enrich", json={"text": "python"})
    assert response.status_code == 200

    print("[OK] API smoke test completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
