#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from statistics import mean
from typing import Iterable, Tuple

from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parent.parent
PAIRS_PATH = ROOT / "data" / "evaluation_pairs.json"
BASE_MODEL_PATH = ROOT / "models" / "api_downloaded" / "all-MiniLM-L6-v2"
TRAINED_MODEL_PATH = ROOT / "models" / "user_trained" / "all-MiniLM-L6-v2-aisca"
REPORT_PATH = ROOT / "data" / "model_evaluation_report.json"


def load_pairs() -> dict:
    return json.loads(PAIRS_PATH.read_text(encoding="utf-8"))


def similarity(model: SentenceTransformer, text1: str, text2: str) -> float:
    emb1 = model.encode(text1)
    emb2 = model.encode(text2)
    return float(model.similarity(emb1, emb2)[0][0])


def evaluate_split(model: SentenceTransformer, pairs: Iterable[Tuple[str, str]]) -> list[float]:
    return [similarity(model, left, right) for left, right in pairs]


def evaluate_model(model_path: Path) -> dict:
    model = SentenceTransformer(str(model_path))
    payload = load_pairs()
    positive_scores = evaluate_split(model, payload["positive_pairs"])
    negative_scores = evaluate_split(model, payload["negative_pairs"])
    return {
        "model_path": str(model_path),
        "positive_mean": round(mean(positive_scores), 4),
        "negative_mean": round(mean(negative_scores), 4),
        "separation_margin": round(mean(positive_scores) - mean(negative_scores), 4),
        "positive_scores": [round(score, 4) for score in positive_scores],
        "negative_scores": [round(score, 4) for score in negative_scores],
    }


def main() -> int:
    report = {
        "base_model": evaluate_model(BASE_MODEL_PATH),
        "comparison_available": TRAINED_MODEL_PATH.exists(),
    }

    if TRAINED_MODEL_PATH.exists():
        report["trained_model"] = evaluate_model(TRAINED_MODEL_PATH)
        report["winner"] = (
            "trained_model"
            if report["trained_model"]["separation_margin"] >= report["base_model"]["separation_margin"]
            else "base_model"
        )
    else:
        report["winner"] = "base_model"
        report["notes"] = (
            "No user-trained model is shipped in this repository version. "
            "Evaluation is limited to the local base SBERT model."
        )

    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
