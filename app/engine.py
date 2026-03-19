from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
from sentence_transformers import SentenceTransformer, util

from app.utils import DATA_DIR, load_json


@dataclass
class Competency:
    id: str
    name: str
    description: str
    block_id: str
    keywords: List[str]

    @property
    def text(self) -> str:
        kw = ", ".join(self.keywords)
        return f"{self.name} - {self.description}. Keywords: {kw}"


@dataclass
class Block:
    id: str
    name: str
    description: str
    weight: float
    competencies: List[Competency]


@dataclass
class JobProfile:
    id: str
    title: str
    summary: str
    required_competencies: List[str]


class SemanticEngine:
    """Semantic engine based on SBERT and cosine similarity."""

    def __init__(
        self,
        competency_path: Path | None = None,
        job_path: Path | None = None,
        model_name: str = "all-MiniLM-L6-v2",
    ) -> None:
        self.competency_path = competency_path or DATA_DIR / "competencies.json"
        self.job_path = job_path or DATA_DIR / "job_profiles.json"
        self.blocks: List[Block] = self._load_blocks()
        self.jobs: List[JobProfile] = self._load_jobs()
        self.model = self._load_model(model_name)
        self.competency_lookup = {
            comp.id: comp for block in self.blocks for comp in block.competencies
        }

    def _load_model(self, model_name: str) -> SentenceTransformer:
        """Load the local base model from the project structure, or download it if absent."""
        root = Path(__file__).resolve().parent.parent
        model_locations = [
            ("API_DOWNLOADED", root / "models" / "api_downloaded" / model_name),
            ("LEGACY_API", root / "api_models" / model_name),
            ("LEGACY_LOCAL", root / "models" / model_name),
        ]

        for source_name, model_path in model_locations:
            if not model_path.exists():
                continue
            try:
                print(f"[MODEL] Chargement depuis {source_name}: {model_path}")
                return SentenceTransformer(str(model_path))
            except Exception as exc:
                print(f"[WARN] Erreur chargement {source_name} ({exc}), fallback...")

        download_root = root / "models" / "api_downloaded"
        download_root.mkdir(parents=True, exist_ok=True)
        local_path = download_root / model_name

        print(f"[DOWNLOAD] Telechargement du modele: {model_name}")
        model = SentenceTransformer(f"sentence-transformers/{model_name}")
        print(f"[SAVE] Sauvegarde local dans: {local_path}")
        model.save(str(local_path))
        return model

    def _load_blocks(self) -> List[Block]:
        payload = load_json(self.competency_path, default={"blocks": []})
        blocks: List[Block] = []
        for block in payload.get("blocks", []):
            competencies = [
                Competency(
                    id=comp["id"],
                    name=comp["name"],
                    description=comp.get("description", ""),
                    block_id=block["id"],
                    keywords=comp.get("keywords", []),
                )
                for comp in block.get("competencies", [])
            ]
            blocks.append(
                Block(
                    id=block["id"],
                    name=block["name"],
                    description=block.get("description", ""),
                    weight=float(block.get("weight", 1.0)),
                    competencies=competencies,
                )
            )
        return blocks

    def _load_jobs(self) -> List[JobProfile]:
        payload = load_json(self.job_path, default={"jobs": []})
        return [
            JobProfile(
                id=job["id"],
                title=job["title"],
                summary=job.get("summary", ""),
                required_competencies=job.get("required_competencies", []),
            )
            for job in payload.get("jobs", [])
        ]

    def encode(self, texts: Sequence[str]):
        if not texts:
            return None
        cleaned = [t for t in texts if t and t.strip()]
        if not cleaned:
            return None
        return self.model.encode(
            cleaned, convert_to_tensor=True, normalize_embeddings=True
        )

    def analyze(self, user_sentences: List[str]) -> Dict[str, Any]:
        user_sentences = [s for s in user_sentences if s]
        if not user_sentences:
            raise ValueError("User sentences list is empty.")

        user_embeddings = self.encode(user_sentences)
        block_results = []
        block_weighted_scores = []
        competency_scores: Dict[str, float] = {}
        competency_details: Dict[str, Dict[str, Any]] = {}
        for block in self.blocks:
            comp_texts = [comp.text for comp in block.competencies]
            comp_embeddings = self.encode(comp_texts)
            sims = util.cos_sim(user_embeddings, comp_embeddings)
            comp_score_entries = []
            for idx, comp in enumerate(block.competencies):
                score = float(sims[:, idx].max().item())
                best_user_index = int(sims[:, idx].argmax().item())
                evidence_sentence = user_sentences[best_user_index]
                competency_scores[comp.id] = score
                detail = {
                    "id": comp.id,
                    "name": comp.name,
                    "block": block.name,
                    "block_id": block.id,
                    "score": score,
                    "evidence_sentence": evidence_sentence,
                    "evidence_index": best_user_index,
                }
                competency_details[comp.id] = detail
                comp_score_entries.append({"competency": comp, "detail": detail})
            block_score = float(
                np.mean([entry["detail"]["score"] for entry in comp_score_entries])
            )
            strengths = [
                {
                    **entry["detail"],
                }
                for entry in comp_score_entries
                if entry["detail"]["score"] >= 0.55
            ]
            gaps = [
                {
                    **entry["detail"],
                }
                for entry in comp_score_entries
                if entry["detail"]["score"] < 0.45
            ]
            matched_competencies = sorted(
                ({**entry["detail"]} for entry in comp_score_entries),
                key=lambda item: item["score"],
                reverse=True,
            )

            block_results.append(
                {
                    "id": block.id,
                    "name": block.name,
                    "description": block.description,
                    "score": block_score,
                    "weight": block.weight,
                    "strengths": strengths,
                    "gaps": gaps,
                    "matched_competencies": matched_competencies,
                }
            )
            block_weighted_scores.append(block_score * block.weight)

        total_weight = sum(block.weight for block in self.blocks) or 1.0
        coverage_score = sum(block_weighted_scores) / total_weight
        job_rankings = self._rank_jobs(competency_details)

        gaps_sorted = sorted(
            competency_details.values(),
            key=lambda item: item["score"],
        )

        all_strengths = []
        for block in block_results:
            all_strengths.extend(block.get("strengths", []))
        strengths_sorted = sorted(all_strengths, key=lambda x: x["score"], reverse=True)
        competency_evidence = sorted(
            competency_details.values(),
            key=lambda item: item["score"],
            reverse=True,
        )

        return {
            "coverage_score": coverage_score,
            "coverage_band": self._coverage_band(coverage_score),
            "blocks": block_results,
            "jobs": job_rankings[:3],
            "skills_to_improve": gaps_sorted[:5],
            "strengths": strengths_sorted,
            "competency_evidence": competency_evidence,
        }

    def _rank_jobs(self, competency_details: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        rankings: List[Tuple[float, JobProfile]] = []
        ranking_payloads: Dict[str, Dict[str, Any]] = {}
        for job in self.jobs:
            if not job.required_competencies:
                continue
            required_competencies = []
            for comp_id in job.required_competencies:
                detail = competency_details.get(comp_id, {})
                comp = self.competency_lookup.get(comp_id)
                required_competencies.append(
                    {
                        "id": comp_id,
                        "name": comp.name if comp else comp_id,
                        "score": detail.get("score", 0.0),
                        "block": detail.get("block", self._block_name(comp.block_id) if comp else ""),
                        "evidence_sentence": detail.get("evidence_sentence", ""),
                        "evidence_index": detail.get("evidence_index", -1),
                    }
                )
            comp_scores = [item["score"] for item in required_competencies]
            score = float(np.mean(comp_scores))
            rankings.append((score, job))
            supporting_competencies = sorted(
                required_competencies,
                key=lambda item: item["score"],
                reverse=True,
            )
            matched_competencies = sorted(
                [item for item in required_competencies if item["score"] >= 0.55],
                key=lambda item: item["score"],
                reverse=True,
            )
            gap_competencies = sorted(
                [item for item in required_competencies if item["score"] < 0.45],
                key=lambda item: item["score"],
            )
            ranking_payloads[job.id] = {
                "id": job.id,
                "title": job.title,
                "summary": job.summary,
                "score": round(score, 3),
                "coverage_band": self._coverage_band(score),
                "required_competencies_details": required_competencies,
                "supporting_competencies": supporting_competencies[:3],
                "matched_competencies": matched_competencies,
                "gap_competencies": gap_competencies,
                "explanation": self._build_job_explanation(
                    job.title,
                    matched_competencies or supporting_competencies[:2],
                    gap_competencies,
                ),
            }
        rankings.sort(key=lambda item: item[0], reverse=True)
        top_three = rankings[:3]
        return [ranking_payloads[job.id] for score, job in top_three]

    def _block_name(self, block_id: str) -> str:
        for block in self.blocks:
            if block.id == block_id:
                return block.name
        return block_id

    @staticmethod
    def _coverage_band(score: float) -> str:
        if score >= 0.7:
            return "strong"
        if score >= 0.5:
            return "medium"
        return "emerging"

    @staticmethod
    def _build_job_explanation(
        job_title: str,
        matched_competencies: List[Dict[str, Any]],
        gap_competencies: List[Dict[str, Any]],
    ) -> str:
        strong_names = ", ".join(item["name"] for item in matched_competencies[:2])
        gap_names = ", ".join(item["name"] for item in gap_competencies[:2])

        if strong_names and gap_names:
            return (
                f"{job_title} is supported by {strong_names}, with the main gap on "
                f"{gap_names}."
            )
        if strong_names:
            return f"{job_title} is mainly supported by {strong_names}."
        if gap_names:
            return f"{job_title} remains limited by gaps on {gap_names}."
        return f"{job_title} is proposed from the overall weighted semantic coverage."
