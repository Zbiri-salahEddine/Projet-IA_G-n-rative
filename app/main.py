from __future__ import annotations

import json
import sys
import uuid
from datetime import datetime
from itertools import zip_longest
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from app.engine import SemanticEngine  # noqa: E402
from app.genai import GenAIClient  # noqa: E402
from app.pipeline import SemanticPipelineResult, run_semantic_pipeline  # noqa: E402
from app.utils import DATA_DIR, append_json_list  # noqa: E402


TOOL_OPTIONS = [
    "Python",
    "SQL",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "PyTorch",
    "TensorFlow",
    "spaCy",
    "Hugging Face",
    "Docker",
    "Airflow",
    "Spark",
    "Power BI",
    "Tableau",
]

METHODOLOGY_OPTIONS = [
    "Agile / Scrum",
    "Kanban",
    "CRISP-DM",
    "MLOps",
    "CI/CD",
    "Test-driven development",
]

LEARNING_FORMAT_OPTIONS = [
    "Self-paced MOOCs",
    "Hands-on labs",
    "Mentoring",
    "Bootcamps",
    "Workshops",
]

WORK_MODE_OPTIONS = [
    "On-site",
    "Hybrid",
    "Remote",
]

LANGUAGE_OPTIONS = [
    "French",
    "English",
    "Arabic",
    "Spanish",
]

CERTIFICATION_OPTIONS = [
    "Google Data Analytics",
    "Azure AI Fundamentals",
    "AWS Machine Learning",
    "Databricks Lakehouse",
    "TensorFlow Developer",
]

NLP_EXPERIENCE_OPTIONS = [
    "Never",
    "POC / prototype only",
    "Production deployment",
]

LIKERT_SKILLS = [
    "Python",
    "Data Visualization",
    "Machine Learning",
    "NLP",
]

GUIDED_EXPERIENCE_OPTIONS = [
    "Not specified",
    "No exposure",
    "Coursework / guided labs",
    "Hands-on projects",
    "Production use",
]

GUIDED_QUESTION_CONFIG = [
    {
        "key": "tokenization",
        "label": "Tokenization and text preprocessing",
        "prompt": "Experience with tokenization and text preprocessing",
    },
    {
        "key": "embeddings",
        "label": "Embeddings and transformers",
        "prompt": "Experience with embeddings and transformers",
    },
    {
        "key": "model_evaluation",
        "label": "Model evaluation metrics",
        "prompt": "Experience with model evaluation metrics",
    },
    {
        "key": "deployment",
        "label": "ML or NLP deployment",
        "prompt": "Experience with ML or NLP deployment",
    },
    {
        "key": "data_pipelines",
        "label": "Data pipeline orchestration",
        "prompt": "Experience with data pipeline orchestration",
    },
    {
        "key": "governance",
        "label": "Governance, ethics, or bias mitigation",
        "prompt": "Experience with AI governance, ethics, or bias mitigation",
    },
]


@st.cache_resource(show_spinner="Loading semantic engine...")
def get_engine() -> SemanticEngine:
    return SemanticEngine()


@st.cache_resource(show_spinner="Initializing GenAI client...")
def get_genai() -> GenAIClient:
    return GenAIClient()


def checkbox_group(prefix: str, options: list[str], columns: int = 3) -> list[str]:
    selected = []
    column_items = st.columns(columns)
    for index, option in enumerate(options):
        with column_items[index % columns]:
            if st.checkbox(option, key=f"{prefix}_{index}"):
                selected.append(option)
    return selected


def build_guided_response_sentences(answers: dict[str, str]) -> list[str]:
    sentences = []
    for config in GUIDED_QUESTION_CONFIG:
        answer = answers.get(config["key"], "")
        if answer and answer != "Not specified":
            sentences.append(f"{config['prompt']}: {answer}.")
    return sentences


def persist_response(responses: dict, pipeline: SemanticPipelineResult) -> None:
    payload = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "source": "streamlit",
        "responses": responses,
        "analysis": pipeline.analysis,
        "raw_sentences": pipeline.raw_sentences,
        "user_sentences": pipeline.user_sentences,
        "weak_blocks": pipeline.weak_blocks,
        "plan": pipeline.plan_text,
        "bio": pipeline.bio_text,
    }
    append_json_list(DATA_DIR / "user_responses.json", payload)


def render_header(engine: SemanticEngine, genai: GenAIClient) -> None:
    competency_count = sum(len(block.competencies) for block in engine.blocks)

    st.title("AISCA")
    st.write(
        "Semantic skills mapping aligned with the AISCA brief: hybrid questionnaire, guided questions, "
        "SBERT similarity, weighted scoring, top-3 job recommendations, and controlled GenAI outputs."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Blocks", len(engine.blocks))
    with col2:
        st.metric("Competencies", competency_count)
    with col3:
        st.metric("Target jobs", len(engine.jobs))
    with col4:
        st.metric("GenAI", "Enabled" if genai.enabled else "Fallback")

    st.caption(
        "The semantic engine uses local SentenceTransformer embeddings and cosine similarity. "
        "GenAI is limited to short-input enrichment, one learning plan, and one professional bio, "
        "with an auditable RAG-style evidence trail."
    )


def questionnaire_form(engine: SemanticEngine) -> tuple[bool, dict]:
    role_options = [job.title for job in engine.jobs]
    competency_options = sorted(
        {comp.name for block in engine.blocks for comp in block.competencies}
    )

    with st.form("aisca_form", clear_on_submit=False):
        st.subheader("1. Professional context")
        col1, col2 = st.columns(2)
        with col1:
            current_role = st.text_input("Current role")
            years_exp = st.number_input(
                "Years of experience",
                min_value=0,
                max_value=50,
                value=2,
                step=1,
            )
            education = st.text_input("Education")
        with col2:
            sector = st.text_input("Sector")
            location = st.text_input("Location")
            learning_goal = st.text_input("Target role or short-term goal")

        st.subheader("2. Evidence for semantic matching")
        background = st.text_area(
            "Professional background",
            help="Summarize your experience, missions, and technical environment in 3 to 5 sentences.",
            height=120,
        )
        flagship_project = st.text_area(
            "Project evidence",
            help="Describe one project with context, approach, tools, and outcomes.",
            height=120,
        )
        long_term_goal = st.text_area(
            "Long-term objective",
            help="Explain the direction you want to reach in the next 2 to 3 years.",
            height=80,
        )
        other_notes = st.text_area(
            "Additional context",
            help="Add any relevant evidence: certifications, publications, notable achievements, or constraints.",
            height=80,
        )

        st.subheader("3. Guided questions and structured evidence")
        col1, col2 = st.columns(2)
        with col1:
            tools = st.multiselect("Tools and languages", TOOL_OPTIONS)
            target_roles = st.multiselect("Target jobs", role_options)
            languages = st.multiselect("Languages", LANGUAGE_OPTIONS)
            learning_formats = st.multiselect(
                "Preferred learning formats",
                LEARNING_FORMAT_OPTIONS,
            )
        with col2:
            methodologies = st.multiselect("Methodologies", METHODOLOGY_OPTIONS)
            certifications = st.multiselect(
                "Certifications",
                CERTIFICATION_OPTIONS,
            )
            nlp_experience = st.selectbox(
                "NLP deployment experience",
                NLP_EXPERIENCE_OPTIONS,
            )

        col1, col2 = st.columns(2)
        with col1:
            learning_pace = st.selectbox(
                "Learning pace",
                ["Steady pace", "Accelerated pace", "Project-based pace"],
            )
        with col2:
            training_budget = st.selectbox(
                "Training budget",
                ["No dedicated budget", "Under 500 EUR", "500-1500 EUR", "1500+ EUR"],
            )

        st.caption(
            "Guided questions from the brief: these answers are transformed into semantic evidence for the NLP engine."
        )
        guided_answers = {}
        guided_columns = st.columns(2)
        for index, config in enumerate(GUIDED_QUESTION_CONFIG):
            with guided_columns[index % 2]:
                guided_answers[config["key"]] = st.selectbox(
                    config["label"],
                    GUIDED_EXPERIENCE_OPTIONS,
                    key=f"guided_{config['key']}",
                )

        st.write("Competency checklist")
        st.caption(
            "Select the competency areas you want the system to compare more explicitly against the reference framework."
        )
        selected_competencies = checkbox_group(
            "selected_competencies",
            competency_options,
            columns=3,
        )

        st.write("Work mode preferences")
        work_mode = checkbox_group("work_mode", WORK_MODE_OPTIONS, columns=3)

        st.subheader("4. Guided self-assessment")
        st.caption("Likert scale required by the brief: 1 = beginner, 5 = advanced.")
        likert_values = {}
        cols = st.columns(len(LIKERT_SKILLS))
        for column, skill in zip(cols, LIKERT_SKILLS):
            with column:
                likert_values[skill] = st.slider(skill, 1, 5, 3)

        submitted = st.form_submit_button("Analyze profile", use_container_width=True)

    guided_responses = build_guided_response_sentences(guided_answers)
    responses = {
        "firstname": "",
        "lastname": "",
        "current_role": current_role,
        "years_exp": years_exp,
        "education": education,
        "location": location,
        "industry": sector,
        "background": background,
        "flagship_project": flagship_project,
        "learning_goal": learning_goal,
        "long_term_goal": long_term_goal,
        "other_notes": other_notes,
        "tools": tools,
        "methodologies": methodologies,
        "career_interests": target_roles,
        "target_roles": target_roles,
        "nlp_experience": nlp_experience,
        "guided_responses": guided_responses,
        "selected_competencies": selected_competencies,
        "likert": likert_values,
        "languages": languages,
        "certifications": certifications,
        "learning_format": learning_formats,
        "learning_formats": learning_formats,
        "work_mode": work_mode,
        "soft_skills": {},
        "technical_skills": {},
        "learning_pace": learning_pace,
        "budget": training_budget,
        "certif_interest": [],
        "sector": sector,
    }
    return submitted, responses


def plot_block_scores(blocks: list[dict]) -> tuple[go.Figure, go.Figure, pd.DataFrame]:
    df = pd.DataFrame(blocks)
    df["score_pct"] = (df["score"] * 100).round(1)

    radar = go.Figure(
        data=go.Scatterpolar(
            r=df["score"],
            theta=df["name"],
            fill="toself",
            line=dict(color="#1f77b4", width=2),
            fillcolor="rgba(31, 119, 180, 0.2)",
            name="Coverage",
        )
    )
    radar.update_layout(
        title="Coverage by competency block",
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40),
        height=420,
    )

    bars = go.Figure(
        data=[
            go.Bar(
                x=df["name"],
                y=df["score_pct"],
                text=[f"{value:.1f}%" for value in df["score_pct"]],
                textposition="outside",
                marker_color="#1f77b4",
            )
        ]
    )
    bars.update_layout(
        title="Weighted block scores",
        xaxis_title="Competency block",
        yaxis_title="Score (%)",
        yaxis=dict(range=[0, 100]),
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40),
        height=380,
    )

    return radar, bars, df


def plot_job_rankings(jobs: list[dict]) -> go.Figure | None:
    if not jobs:
        return None

    df = pd.DataFrame(jobs)
    figure = go.Figure(
        data=[
            go.Bar(
                x=df["score"],
                y=df["title"],
                orientation="h",
                text=[f"{value * 100:.1f}%" for value in df["score"]],
                textposition="outside",
                marker_color="#2ca02c",
            )
        ]
    )
    figure.update_layout(
        title="Top 3 job recommendations",
        xaxis_title="Match score",
        xaxis=dict(range=[0, 1]),
        template="plotly_white",
        margin=dict(l=120, r=40, t=60, b=40),
        height=320,
    )
    figure.update_traces(hovertemplate="%{y}<br>%{x:.1%}<extra></extra>")
    return figure


def plot_skill_gaps(skills_to_improve: list[dict]) -> go.Figure | None:
    if not skills_to_improve:
        return None

    df = pd.DataFrame(skills_to_improve)
    df["gap_pct"] = ((1 - df["score"]) * 100).round(1)
    figure = go.Figure(
        data=[
            go.Bar(
                x=df["gap_pct"],
                y=df["name"],
                orientation="h",
                text=[f"{value:.1f}%" for value in df["gap_pct"]],
                textposition="outside",
                marker_color="#d62728",
            )
        ]
    )
    figure.update_layout(
        title="Priority gaps",
        xaxis_title="Gap to close (%)",
        template="plotly_white",
        margin=dict(l=160, r=40, t=60, b=40),
        height=320,
    )
    return figure


def export_payload(responses: dict, pipeline: SemanticPipelineResult) -> dict:
    analysis = pipeline.analysis
    return {
        "generated_at": datetime.now().isoformat(),
        "responses": responses,
        "analysis": analysis,
        "weak_blocks": pipeline.weak_blocks,
        "rag_context": pipeline.rag_context,
        "raw_sentences": pipeline.raw_sentences,
        "user_sentences": pipeline.user_sentences,
        "plan": pipeline.plan_text,
        "bio": pipeline.bio_text,
    }


def render_results(responses: dict, pipeline: SemanticPipelineResult) -> None:
    analysis = pipeline.analysis
    radar_chart, bar_chart, blocks_df = plot_block_scores(analysis["blocks"])
    job_chart = plot_job_rankings(analysis["jobs"])
    gap_chart = plot_skill_gaps(analysis["skills_to_improve"])

    st.divider()
    st.header("Results")

    weak_block_count = len(pipeline.weak_blocks)
    top_job = analysis["jobs"][0]["title"] if analysis["jobs"] else "No recommendation"
    coverage_band = analysis.get("coverage_band", "n/a").title()

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Coverage score", f"{analysis['coverage_score'] * 100:.1f}%")
    with col2:
        st.metric("Coverage band", coverage_band)
    with col3:
        st.metric("Top recommendation", top_job)
    with col4:
        st.metric("Weak blocks", weak_block_count)
    with col5:
        st.metric("Sentences analyzed", len(pipeline.user_sentences))

    tab_overview, tab_jobs, tab_outputs, tab_audit, tab_export = st.tabs(
        [
            "Overview",
            "Jobs",
            "GenAI outputs",
            "RAG / Audit",
            "Export",
        ]
    )

    with tab_overview:
        col_left, col_right = st.columns(2)
        with col_left:
            st.plotly_chart(radar_chart, use_container_width=True)
        with col_right:
            st.plotly_chart(bar_chart, use_container_width=True)

        table = blocks_df[["name", "description", "score", "score_pct"]].copy()
        table.columns = ["Block", "Description", "Score", "Score (%)"]
        table["Score (%)"] = table["Score (%)"].map(lambda value: f"{value:.1f}%")
        st.dataframe(table, use_container_width=True, hide_index=True)

        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("Top strengths")
            if analysis["strengths"]:
                for strength in analysis["strengths"][:5]:
                    st.write(
                        f"- {strength['name']} ({strength['score']:.1%})"
                    )
                    if strength.get("evidence_sentence"):
                        st.caption(f"Evidence: {strength['evidence_sentence']}")
            else:
                st.info("No strong competency detected above the threshold.")
        with col_right:
            st.subheader("Skills to improve")
            if gap_chart is not None:
                st.plotly_chart(gap_chart, use_container_width=True)
            else:
                st.info("No priority gap detected.")

    with tab_jobs:
        if job_chart is not None:
            st.plotly_chart(job_chart, use_container_width=True)

        if analysis["jobs"]:
            for rank, job in enumerate(analysis["jobs"], start=1):
                with st.expander(f"#{rank} {job['title']} - {job['score']:.1%} match", expanded=rank == 1):
                    st.write(job["summary"])
                    if job.get("explanation"):
                        st.caption(job["explanation"])
                    if rank == 1:
                        st.write(
                            "This recommendation is based on the weighted semantic coverage "
                            "computed from the questionnaire evidence."
                        )

                    supporting_competencies = job.get("matched_competencies") or job.get(
                        "supporting_competencies",
                        [],
                    )
                    if supporting_competencies:
                        st.write("Strongest supporting competencies")
                        for competency in supporting_competencies[:3]:
                            st.write(f"- {competency['name']} ({competency['score']:.1%})")
                            if competency.get("evidence_sentence"):
                                st.caption(f"Evidence: {competency['evidence_sentence']}")

                    gap_competencies = job.get("gap_competencies", [])
                    if gap_competencies:
                        st.write("Main gaps")
                        for competency in gap_competencies[:3]:
                            st.write(f"- {competency['name']} ({competency['score']:.1%})")
        else:
            st.warning("No job recommendation available.")

    with tab_outputs:
        st.subheader("Learning plan")
        st.write(pipeline.plan_text)

        st.subheader("Professional bio")
        st.write(pipeline.bio_text)

        weak_block_names = [block["name"] for block in pipeline.weak_blocks]
        if weak_block_names:
            st.caption(f"Plan focused on weak blocks: {', '.join(weak_block_names)}.")

    with tab_audit:
        st.subheader("Original vs enriched sentences")
        for index, (original, enriched) in enumerate(
            zip_longest(pipeline.raw_sentences, pipeline.user_sentences, fillvalue=""),
            start=1,
        ):
            with st.expander(f"Sentence {index}", expanded=False):
                st.code(f"Original:\n{original or '(empty)'}", language="text")
                st.code(f"Used by engine:\n{enriched or '(empty)'}", language="text")

        st.subheader("Retrieved competency evidence")
        evidence_df = pd.DataFrame(analysis.get("competency_evidence", []))
        if not evidence_df.empty:
            evidence_table = evidence_df[
                ["name", "block", "score", "evidence_sentence"]
            ].copy()
            evidence_table.columns = ["Competency", "Block", "Score", "Best evidence"]
            evidence_table["Score"] = evidence_table["Score"].map(lambda value: f"{value:.1%}")
            st.dataframe(evidence_table, use_container_width=True, hide_index=True)
        else:
            st.info("No competency evidence available.")

        st.subheader("Structured summary")
        st.json(
            {
                "coverage_score": analysis["coverage_score"],
                "coverage_band": analysis.get("coverage_band", ""),
                "blocks": len(analysis["blocks"]),
                "jobs": len(analysis["jobs"]),
                "weak_blocks": [block["name"] for block in pipeline.weak_blocks],
                "target_roles": responses["target_roles"],
            }
        )

        st.subheader("RAG context used for GenAI")
        st.json(pipeline.rag_context)

    with tab_export:
        payload = export_payload(responses, pipeline)
        csv_export = blocks_df[["name", "score"]].to_csv(index=False)

        col_left, col_right = st.columns(2)
        with col_left:
            st.download_button(
                label="Download JSON report",
                data=json.dumps(payload, indent=2),
                file_name=f"aisca_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True,
            )
        with col_right:
            st.download_button(
                label="Download block scores (CSV)",
                data=csv_export,
                file_name=f"aisca_block_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True,
            )


def main() -> None:
    st.set_page_config(
        page_title="AISCA",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    engine = get_engine()
    genai = get_genai()

    render_header(engine, genai)
    submitted, responses = questionnaire_form(engine)

    if not submitted:
        st.info(
            "Complete the questionnaire, then launch the analysis to compute semantic coverage "
            "and top-3 job recommendations."
        )
        return

    with st.spinner("Running semantic pipeline..."):
        pipeline = run_semantic_pipeline(engine, genai, responses)
        persist_response(responses, pipeline)

    st.success("Analysis completed.")
    render_results(responses, pipeline)


if __name__ == "__main__":
    main()
