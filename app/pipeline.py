from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple

from app.engine import SemanticEngine
from app.genai import GenAIClient
from app.utils import list_to_sentence, normalize_text, sentence_from_likert


@dataclass
class SemanticPipelineResult:
    user_sentences: List[str]
    raw_sentences: List[str]
    analysis: Dict[str, Any]
    weak_blocks: List[Dict[str, Any]]
    rag_context: Dict[str, Any]
    plan_text: str
    bio_text: str


def _needs_fallback(text: str) -> bool:
    sanitized = (text or "").replace("`", "").strip().lower()
    return sanitized in {"", "undefined"}


def _join_mapping_values(label: str, values: Dict[str, Any]) -> str:
    if not values:
        return ""
    ordered = [f"{key}: {value}" for key, value in values.items()]
    return list_to_sentence(label, ordered)


def build_semantic_inputs(responses: Dict[str, Any]) -> List[str]:
    raw_sentences = [
        normalize_text(responses.get("background", "")),
        normalize_text(responses.get("flagship_project", "")),
        normalize_text(responses.get("learning_goal", "")),
        normalize_text(responses.get("long_term_goal", "")),
        normalize_text(responses.get("other_notes", "")),
        normalize_text(list_to_sentence("Current role", [responses.get("current_role", "")])),
        normalize_text(list_to_sentence("Education", [responses.get("education", "")])),
        normalize_text(list_to_sentence("Industry", [responses.get("industry", responses.get("sector", ""))])),
        normalize_text(list_to_sentence("Location", [responses.get("location", "")])),
        normalize_text(list_to_sentence("Target roles", responses.get("career_interests", responses.get("target_roles", [])))),
        normalize_text(list_to_sentence("Languages", responses.get("languages", []))),
        normalize_text(list_to_sentence("Certifications", responses.get("certifications", []))),
        normalize_text(list_to_sentence("Learning format", responses.get("learning_format", responses.get("learning_formats", [])))),
        normalize_text(list_to_sentence("Work mode", responses.get("work_mode", []))),
        normalize_text(list_to_sentence("Declared competency areas", responses.get("selected_competencies", []))),
        normalize_text(list_to_sentence("Tools", responses.get("tools", []))),
        normalize_text(list_to_sentence("Methodologies", responses.get("methodologies", []))),
        normalize_text(list_to_sentence("Certification interest", responses.get("certif_interest", []))),
        normalize_text(_join_mapping_values("Technical skills", responses.get("technical_skills", {}))),
        normalize_text(_join_mapping_values("Soft skills", responses.get("soft_skills", {}))),
        normalize_text(list_to_sentence("Learning pace", [responses.get("learning_pace", "")])),
        normalize_text(list_to_sentence("Training budget", [responses.get("budget", responses.get("training_budget", ""))])),
    ]

    likert = responses.get("likert", {})
    for skill, level in likert.items():
        raw_sentences.append(sentence_from_likert(skill, level))

    for guided_response in responses.get("guided_responses", []):
        normalized = normalize_text(guided_response)
        if normalized:
            raw_sentences.append(normalized)

    nlp_experience = responses.get("nlp_experience", "")
    if nlp_experience:
        raw_sentences.append(f"NLP deployment experience: {nlp_experience}.")

    years_exp = responses.get("years_exp", responses.get("experience_years", 0))
    if years_exp:
        raw_sentences.append(f"Professional experience: {years_exp} years.")

    return [sentence for sentence in raw_sentences if sentence]


def enrich_sentences(genai: GenAIClient, raw_sentences: List[str]) -> List[str]:
    enriched = genai.enrich_short_sentences(raw_sentences)
    cleaned = []
    for original, candidate in zip(raw_sentences, enriched):
        final_sentence = (candidate or "").strip()
        if _needs_fallback(final_sentence):
            final_sentence = original
        cleaned.append(final_sentence)
    return cleaned


def build_rag_context(
    responses: Dict[str, Any],
    analysis: Dict[str, Any],
    weak_blocks: List[Dict[str, Any]],
) -> Dict[str, Any]:
    return {
        "coverage_score": analysis["coverage_score"],
        "coverage_band": analysis.get("coverage_band", ""),
        "weak_blocks": weak_blocks,
        "skills_to_improve": analysis["skills_to_improve"],
        "target_roles": analysis["jobs"],
        "retrieved_evidence": analysis.get("competency_evidence", []),
        "learning_goal": responses.get("learning_goal", ""),
        "background": responses.get("background", ""),
        "flagship_project": responses.get("flagship_project", ""),
        "selected_competencies": responses.get("selected_competencies", []),
        "guided_responses": responses.get("guided_responses", []),
        "tools": responses.get("tools", []),
        "methodologies": responses.get("methodologies", []),
    }


def run_semantic_pipeline(
    engine: SemanticEngine,
    genai: GenAIClient,
    responses: Dict[str, Any],
) -> SemanticPipelineResult:
    raw_sentences = build_semantic_inputs(responses)
    user_sentences = enrich_sentences(genai, raw_sentences)
    analysis = engine.analyze(user_sentences)
    weak_blocks = [block for block in analysis["blocks"] if block["score"] < 0.5]
    rag_context = build_rag_context(responses, analysis, weak_blocks)
    plan_text = genai.generate_plan(rag_context)
    bio_text = genai.generate_bio(rag_context)
    return SemanticPipelineResult(
        user_sentences=user_sentences,
        raw_sentences=raw_sentences,
        analysis=analysis,
        weak_blocks=weak_blocks,
        rag_context=rag_context,
        plan_text=plan_text,
        bio_text=bio_text,
    )


def coerce_api_payload_to_responses(payload: Dict[str, Any]) -> Dict[str, Any]:
    technical_skills = payload.get("technical_skills", {})
    soft_skills = payload.get("soft_skills", {})
    learning_formats = payload.get("learning_formats", [])
    target_roles = payload.get("target_roles", [])

    return {
        "firstname": payload.get("name", "").split(" ")[0] if payload.get("name") else "",
        "lastname": " ".join(payload.get("name", "").split(" ")[1:]) if payload.get("name") else "",
        "current_role": payload.get("current_role", ""),
        "years_exp": payload.get("experience_years", 0),
        "education": payload.get("education", ""),
        "location": payload.get("location", ""),
        "industry": payload.get("sector", ""),
        "work_mode": payload.get("work_mode", []),
        "background": payload.get("background", ""),
        "flagship_project": payload.get("flagship_project", ""),
        "likert": payload.get("likert", {}),
        "tools": payload.get("tools", list(technical_skills.keys())),
        "methodologies": payload.get("methodologies", []),
        "nlp_experience": payload.get("nlp_experience", ""),
        "certifications": payload.get("certifications", []),
        "languages": payload.get("languages", []),
        "soft_skills": soft_skills,
        "technical_skills": technical_skills,
        "learning_goal": payload.get("learning_goal", ""),
        "long_term_goal": payload.get("long_term_goal", ""),
        "career_interests": target_roles,
        "learning_pace": payload.get("learning_pace", ""),
        "learning_format": learning_formats,
        "budget": payload.get("training_budget", ""),
        "certif_interest": payload.get("certif_interest", []),
        "other_notes": payload.get("other_notes", ""),
        "target_roles": target_roles,
        "learning_formats": learning_formats,
        "sector": payload.get("sector", ""),
        "selected_competencies": payload.get("selected_competencies", []),
        "guided_responses": payload.get("guided_responses", []),
    }
