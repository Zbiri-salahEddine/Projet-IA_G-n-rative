from __future__ import annotations

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover - optional dependency
    genai = None

from app.utils import JSONCache, append_jsonl, hash_prompt


GENAI_LOG_FILE = Path(__file__).resolve().parent.parent / "data" / "genai_calls.jsonl"


class GenAIClient:
    """Thin wrapper around a GenAI provider with automatic caching."""

    def __init__(
        self,
        model: Optional[str] = None,
        cache: Optional[JSONCache] = None,
    ) -> None:
        self.provider = os.getenv("GENAI_PROVIDER", "gemini").lower()
        self.api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GENAI_API_KEY")
        self.model_name = model or os.getenv("GENAI_MODEL", "gemini-1.5-flash")
        self.cache = cache or JSONCache()
        self.enabled = bool(self.api_key and genai is not None)
        if self.enabled and self.provider == "gemini":
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
        else:
            self.model = None

    def enrich_short_sentences(self, sentences: List[str]) -> List[str]:
        """Enrichit toutes les phrases courtes en un seul appel LLM."""
        enriched = sentences[:]
        short_indices = [
            idx for idx, sentence in enumerate(sentences)
            if sentence and len(sentence.split()) < 5
        ]
        if not short_indices:
            return enriched

        short_fragments = [sentences[idx] for idx in short_indices]
        if not self.enabled or self.model is None:
            for offset, idx in enumerate(short_indices):
                enriched[idx] = self._fallback_enrichment(short_fragments[offset])
            return enriched

        prompt = (
            "Tu reçois plusieurs fragments très courts décrivant des compétences. "
            "Enrichis chacun avec du contexte technique (<=40 mots) et renvoie le résultat "
            "EXCLUSIVEMENT sous forme JSON : {\"results\": [\"phrase1\", \"phrase2\", ...]} "
            f"Fragments: {short_fragments}"
        )
        response = self._generate_once("enrich_batch", prompt)
        replacements = self._parse_json_list(response, len(short_fragments))
        for offset, idx in enumerate(short_indices):
            candidate = (replacements[offset] or "").strip()
            if not candidate or candidate.lower() == "undefined":
                candidate = short_fragments[offset]
            enriched[idx] = candidate
        return enriched

    def generate_plan(self, insights: Dict[str, Any]) -> str:
        prompt = (
            "You are an expert career coach. Based on the JSON insights below, "
            "produce a single actionable skill development plan. "
            "The plan MUST address the 'weak_blocks' and 'skills_to_improve'. "
            "Format the output as a numbered list of 3 concrete steps. "
            "keep it concise and professional.\n"
            f"Insights:\n{insights}"
        )
        return self._generate_once("plan", prompt) or "Unable to generate plan."

    def generate_bio(self, summary: Dict[str, Any]) -> str:
        prompt = (
            "Write a professional 'Executive Summary' style biography (max 80 words). "
            "Focus on the candidate's strengths, experience, and the recommended role. "
            "Do not use bullet points, just a strong paragraph.\n"
            f"Details: {summary}"
        )
        return self._generate_once("bio", prompt) or "Unable to generate bio."

    # internal helpers -----------------------------------------------------
    def _generate_once(self, bucket: str, prompt: str) -> Optional[str]:
        cache_key = hash_prompt(bucket, prompt)
        cached = self.cache.get(cache_key)
        if cached:
            self._log_call(bucket=bucket, cached=True, prompt=prompt)
            return cached["value"]

        if self.enabled and self.model is not None:
            try:
                response = self.model.generate_content(prompt)
                text = response.text if hasattr(response, "text") else str(response)
            except Exception:
                text = self._fallback_generation(bucket, prompt)
        else:
            text = self._fallback_generation(bucket, prompt)

        if text:
            self.cache.set(cache_key, text)
        self._log_call(bucket=bucket, cached=False, prompt=prompt)
        return text

    def _log_call(self, bucket: str, cached: bool, prompt: str) -> None:
        append_jsonl(
            GENAI_LOG_FILE,
            {
                "timestamp": datetime.utcnow().isoformat(),
                "bucket": bucket,
                "cached": cached,
                "provider": self.provider,
                "model": self.model_name,
                "enabled": self.enabled,
                "prompt_length": len(prompt),
            },
        )

    def _fallback_generation(self, bucket: str, prompt: str) -> str:
        if bucket == "plan":
            return (
                "1. Consolidate fundamentals with a focused refresher on statistics "
                "and Python pipelines.\n"
                "2. Build two hands-on projects covering ML/NLP gaps and document "
                "lessons learned.\n"
                "3. Engage with the community (meetups, code reviews) and measure "
                "progress monthly."
            )
        if bucket == "bio":
            return (
                "Data professional combining strong analytical foundations with a "
                "growing focus on applied machine learning and NLP, eager to take on "
                "impactful projects that bridge insights and delivery."
            )
        return ""

    @staticmethod
    def _fallback_enrichment(fragment: str) -> str:
        cleaned = (fragment or "").strip().rstrip(".")
        if not cleaned:
            return ""
        return (
            f"{cleaned}. Demonstrated in practical data or AI work with clear technical context."
        )

    @staticmethod
    def _parse_json_list(payload: Optional[str], expected: int) -> List[str]:
        """Essaie de parser la réponse JSON, avec gestion robuste du markdown."""
        if not payload:
            return [""] * expected
        
        # Nettoyage des balises markdown (```json ... ```)
        cleaned = payload.strip()
        if "```" in cleaned:
            # On essaie d'extraire le bloc de code
            lines = cleaned.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()
            
        try:
            data = json.loads(cleaned)
            results = data.get("results", [])
            if len(results) == expected:
                return [str(item) for item in results]
        except json.JSONDecodeError:
            pass
            
        # fallback : coupe la réponse en lignes.
        lines = [line.strip() for line in payload.splitlines() if line.strip()]
        while len(lines) < expected:
            lines.append(lines[-1] if lines else "")
        return lines[:expected]

