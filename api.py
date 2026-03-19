from __future__ import annotations

import os
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

os.environ["TOKENIZERS_PARALLELISM"] = "false"

from app.engine import SemanticEngine  # noqa: E402
from app.genai import GenAIClient  # noqa: E402
from app.pipeline import coerce_api_payload_to_responses, run_semantic_pipeline  # noqa: E402
from app.utils import DATA_DIR, append_json_list, normalize_text  # noqa: E402


class CompetencyResponse(BaseModel):
    id: str
    name: str
    description: str
    block_id: str
    keywords: List[str]


class BlockResponse(BaseModel):
    id: str
    name: str
    description: str
    weight: float
    competency_count: int


class JobProfileResponse(BaseModel):
    id: str
    title: str
    summary: str
    required_competencies: List[str]


class UserResponsesInput(BaseModel):
    name: str = Field(..., description="Nom complet de l'utilisateur")
    experience_years: int = Field(default=0, ge=0)
    education: str = ""
    sector: str = ""
    location: str = ""
    current_role: str = ""
    background: str = ""
    flagship_project: str = ""
    learning_goal: str = ""
    long_term_goal: str = ""
    other_notes: str = ""
    tools: List[str] = Field(default_factory=list)
    methodologies: List[str] = Field(default_factory=list)
    work_mode: List[str] = Field(default_factory=list)
    technical_skills: Dict[str, float] = Field(default_factory=dict)
    soft_skills: Dict[str, float] = Field(default_factory=dict)
    likert: Dict[str, int] = Field(default_factory=dict)
    certifications: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    learning_pace: str = ""
    learning_formats: List[str] = Field(default_factory=list)
    training_budget: str = ""
    target_roles: List[str] = Field(default_factory=list)
    nlp_experience: str = ""
    selected_competencies: List[str] = Field(default_factory=list)
    guided_responses: List[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    user_name: str
    coverage_score: float = Field(..., ge=0, le=1)
    coverage_band: str = ""
    blocks_score: Dict[str, float]
    top_matching_jobs: List[Dict[str, Any]]
    skill_gaps: List[Dict[str, Any]]
    strengths: List[str]
    axes_to_improve: List[str]
    plan: str
    bio: str
    weak_blocks: List[str] = Field(default_factory=list)
    retrieval_evidence: List[Dict[str, Any]] = Field(default_factory=list)
    rag_context: Dict[str, Any] = Field(default_factory=dict)


class SemanticSimilarityRequest(BaseModel):
    text1: str
    text2: str


class SemanticSimilarityResponse(BaseModel):
    text1: str
    text2: str
    similarity_score: float = Field(..., ge=0, le=1)
    interpretation: str


class EnrichmentRequest(BaseModel):
    text: str
    context: Optional[str] = None


class EnrichmentResponse(BaseModel):
    original_text: str
    enriched_text: str
    genai_enabled: bool


app = FastAPI(
    title="AISCA API",
    description="API aligned with the AISCA semantic pipeline.",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine: SemanticEngine | None = None
genai_client: GenAIClient | None = None


def init_models() -> None:
    global engine, genai_client
    engine = SemanticEngine()
    genai_client = GenAIClient()


@app.on_event("startup")
async def startup() -> None:
    init_models()


def require_engine() -> SemanticEngine:
    if engine is None:
        init_models()
    if engine is None:
        raise HTTPException(status_code=503, detail="Semantic engine not loaded")
    return engine


def require_genai() -> GenAIClient:
    if genai_client is None:
        init_models()
    if genai_client is None:
        raise HTTPException(status_code=503, detail="GenAI client not loaded")
    return genai_client


@app.get("/health")
async def health() -> Dict[str, Any]:
    if engine is None or genai_client is None:
        init_models()
    return {
        "status": "healthy",
        "engine_loaded": engine is not None,
        "genai_enabled": bool(genai_client and genai_client.enabled),
        "model_priority": "models/api_downloaded",
    }


@app.get("/blocks", response_model=List[BlockResponse])
async def get_blocks() -> List[BlockResponse]:
    current_engine = require_engine()
    return [
        BlockResponse(
            id=block.id,
            name=block.name,
            description=block.description,
            weight=block.weight,
            competency_count=len(block.competencies),
        )
        for block in current_engine.blocks
    ]


@app.get("/competencies", response_model=List[CompetencyResponse])
async def get_competencies() -> List[CompetencyResponse]:
    current_engine = require_engine()
    competencies: List[CompetencyResponse] = []
    for block in current_engine.blocks:
        for comp in block.competencies:
            competencies.append(
                CompetencyResponse(
                    id=comp.id,
                    name=comp.name,
                    description=comp.description,
                    block_id=comp.block_id,
                    keywords=comp.keywords,
                )
            )
    return competencies


@app.get("/competencies/{block_id}", response_model=List[CompetencyResponse])
async def get_competencies_by_block(block_id: str) -> List[CompetencyResponse]:
    current_engine = require_engine()
    block = next((item for item in current_engine.blocks if item.id == block_id), None)
    if block is None:
        raise HTTPException(status_code=404, detail=f"Block {block_id} not found")
    return [
        CompetencyResponse(
            id=comp.id,
            name=comp.name,
            description=comp.description,
            block_id=comp.block_id,
            keywords=comp.keywords,
        )
        for comp in block.competencies
    ]


@app.get("/job-profiles", response_model=List[JobProfileResponse])
async def get_job_profiles() -> List[JobProfileResponse]:
    current_engine = require_engine()
    return [
        JobProfileResponse(
            id=job.id,
            title=job.title,
            summary=job.summary,
            required_competencies=job.required_competencies,
        )
        for job in current_engine.jobs
    ]


@app.get("/job-profiles/{job_id}", response_model=JobProfileResponse)
async def get_job_profile(job_id: str) -> JobProfileResponse:
    current_engine = require_engine()
    job = next((item for item in current_engine.jobs if item.id == job_id), None)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job profile {job_id} not found")
    return JobProfileResponse(
        id=job.id,
        title=job.title,
        summary=job.summary,
        required_competencies=job.required_competencies,
    )


@app.post("/analyze", response_model=AnalysisResult)
async def analyze_user(user_responses: UserResponsesInput) -> AnalysisResult:
    current_engine = require_engine()
    current_genai = require_genai()
    try:
        normalized_payload = coerce_api_payload_to_responses(user_responses.model_dump())
        pipeline = run_semantic_pipeline(current_engine, current_genai, normalized_payload)

        append_json_list(
            DATA_DIR / "user_responses.json",
            {
                "id": str(uuid.uuid4()),
                "timestamp": datetime.now().isoformat(),
                "source": "api",
                "responses": normalized_payload,
                "analysis": pipeline.analysis,
                "sentences": pipeline.user_sentences,
            },
        )

        return AnalysisResult(
            user_name=user_responses.name,
            coverage_score=round(pipeline.analysis["coverage_score"], 3),
            coverage_band=pipeline.analysis.get("coverage_band", ""),
            blocks_score={
                block["name"]: round(block["score"], 3)
                for block in pipeline.analysis["blocks"]
            },
            top_matching_jobs=[
                {
                    **job,
                    "match_score": job["score"],
                    "match_percentage": round(job["score"] * 100, 1),
                }
                for job in pipeline.analysis["jobs"]
            ],
            skill_gaps=pipeline.analysis["skills_to_improve"][:8],
            strengths=[item["name"] for item in pipeline.analysis["strengths"][:5]],
            axes_to_improve=[item["name"] for item in pipeline.analysis["skills_to_improve"][:5]],
            plan=pipeline.plan_text,
            bio=pipeline.bio_text,
            weak_blocks=[block["name"] for block in pipeline.weak_blocks],
            retrieval_evidence=pipeline.analysis.get("competency_evidence", []),
            rag_context=pipeline.rag_context,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/semantic-similarity", response_model=SemanticSimilarityResponse)
async def compute_similarity(request: SemanticSimilarityRequest) -> SemanticSimilarityResponse:
    current_engine = require_engine()
    text1 = normalize_text(request.text1)
    text2 = normalize_text(request.text2)
    emb1 = current_engine.model.encode(text1)
    emb2 = current_engine.model.encode(text2)
    similarity = float(current_engine.model.similarity(emb1, emb2)[0][0])
    if similarity >= 0.8:
        interpretation = "very similar"
    elif similarity >= 0.6:
        interpretation = "similar"
    elif similarity >= 0.4:
        interpretation = "moderately similar"
    else:
        interpretation = "weakly similar"
    return SemanticSimilarityResponse(
        text1=request.text1,
        text2=request.text2,
        similarity_score=round(similarity, 3),
        interpretation=interpretation,
    )


@app.post("/enrich", response_model=EnrichmentResponse)
async def enrich_text(request: EnrichmentRequest) -> EnrichmentResponse:
    current_genai = require_genai()
    prompt = request.text
    if request.context:
        prompt = f"{request.text}\nContext: {request.context}"
    enriched = current_genai.enrich_short_sentences([prompt])[0]
    return EnrichmentResponse(
        original_text=request.text,
        enriched_text=enriched or request.text,
        genai_enabled=current_genai.enabled,
    )


@app.get("/")
async def root() -> Dict[str, Any]:
    return {
        "name": "AISCA API",
        "version": "3.0.0",
        "pipeline": [
            "questionnaire",
            "preprocessing",
            "sbert embeddings",
            "cosine similarity",
            "weighted scoring",
            "top-3 jobs",
            "controlled GenAI outputs",
        ],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=int(os.getenv("API_PORT", "8000")),
        reload=os.getenv("ENV", "production") != "production",
    )
