#!/usr/bin/env python3
from __future__ import annotations

import json
import random
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from torch.utils.data import DataLoader

from sentence_transformers import InputExample, SentenceTransformer, losses


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models"
USER_TRAINED_DIR = MODELS_DIR / "user_trained"
API_DOWNLOADED_DIR = MODELS_DIR / "api_downloaded"
BASE_MODEL_NAME = "all-MiniLM-L6-v2"
TRAINED_MODEL_NAME = "all-MiniLM-L6-v2-aisca"
BASE_MODEL_PATH = API_DOWNLOADED_DIR / BASE_MODEL_NAME
OUTPUT_MODEL_PATH = USER_TRAINED_DIR / TRAINED_MODEL_NAME


@dataclass
class CompetencyRecord:
    id: str
    name: str
    description: str
    block_name: str
    block_description: str
    keywords: List[str]

    @property
    def full_text(self) -> str:
        return (
            f"{self.name}. {self.description} "
            f"Block: {self.block_name}. Keywords: {', '.join(self.keywords)}"
        )


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_competencies() -> List[CompetencyRecord]:
    payload = load_json(DATA_DIR / "competencies.json")
    competencies: List[CompetencyRecord] = []
    for block in payload["blocks"]:
        for comp in block["competencies"]:
            competencies.append(
                CompetencyRecord(
                    id=comp["id"],
                    name=comp["name"],
                    description=comp["description"],
                    block_name=block["name"],
                    block_description=block["description"],
                    keywords=comp.get("keywords", []),
                )
            )
    return competencies


def build_training_examples() -> list[InputExample]:
    competencies = load_competencies()
    jobs_payload = load_json(DATA_DIR / "job_profiles.json")
    comp_by_id = {comp.id: comp for comp in competencies}
    examples: list[InputExample] = []

    for comp in competencies:
        keyword_text = ", ".join(comp.keywords)
        examples.extend(
            [
                InputExample(texts=[comp.name, comp.description]),
                InputExample(texts=[comp.name, comp.full_text]),
                InputExample(
                    texts=[
                        comp.full_text,
                        f"{comp.block_name}. {comp.block_description}",
                    ]
                ),
                InputExample(
                    texts=[
                        f"{comp.name} expertise",
                        f"{comp.name}. {keyword_text}",
                    ]
                ),
            ]
        )

    for job in jobs_payload["jobs"]:
        job_text = f"{job['title']}. {job['summary']}"
        for comp_id in job["required_competencies"]:
            comp = comp_by_id[comp_id]
            examples.extend(
                [
                    InputExample(texts=[job_text, comp.full_text]),
                    InputExample(
                        texts=[
                            f"{job['title']} role",
                            f"{comp.name}. {comp.description}",
                        ]
                    ),
                ]
            )

    random.Random(42).shuffle(examples)
    return examples


def train_model() -> Path:
    USER_TRAINED_DIR.mkdir(parents=True, exist_ok=True)
    base_model_source = str(BASE_MODEL_PATH if BASE_MODEL_PATH.exists() else BASE_MODEL_NAME)
    print(f"[TRAIN] Loading base model from: {base_model_source}")
    model = SentenceTransformer(base_model_source)

    train_examples = build_training_examples()
    print(f"[TRAIN] Training examples: {len(train_examples)}")
    train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=8)
    train_loss = losses.MultipleNegativesRankingLoss(model)

    temp_output_path = USER_TRAINED_DIR / f"{TRAINED_MODEL_NAME}.tmp"
    if temp_output_path.exists():
        shutil.rmtree(temp_output_path)

    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        epochs=2,
        warmup_steps=max(1, len(train_dataloader) // 10),
        output_path=str(temp_output_path),
        show_progress_bar=True,
    )

    if OUTPUT_MODEL_PATH.exists():
        shutil.rmtree(OUTPUT_MODEL_PATH)
    temp_output_path.rename(OUTPUT_MODEL_PATH)
    return OUTPUT_MODEL_PATH


def write_metadata(model_path: Path) -> None:
    metadata = {
        "model_name": TRAINED_MODEL_NAME,
        "base_model_name": BASE_MODEL_NAME,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "training_data": [
            "data/competencies.json",
            "data/job_profiles.json",
        ],
        "training_method": "SentenceTransformer fine-tuning with MultipleNegativesRankingLoss",
        "notes": "Light domain adaptation on AISCA competencies and job profiles.",
    }
    (model_path / "training_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )


def main() -> int:
    model_path = train_model()
    write_metadata(model_path)
    print(f"[OK] Trained model saved to: {model_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
