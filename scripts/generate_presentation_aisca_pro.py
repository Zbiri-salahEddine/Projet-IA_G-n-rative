from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "deliverables" / "presentation"
OUTPUT_PPTX = OUTPUT_DIR / "AISCA_presentation_pro.pptx"
OUTPUT_NOTES = OUTPUT_DIR / "AISCA_presentation_pro_notes.md"


COLORS = {
    "ink": RGBColor(17, 24, 39),
    "navy": RGBColor(23, 37, 84),
    "blue": RGBColor(37, 99, 235),
    "teal": RGBColor(13, 148, 136),
    "emerald": RGBColor(5, 150, 105),
    "amber": RGBColor(217, 119, 6),
    "rose": RGBColor(190, 24, 93),
    "slate": RGBColor(71, 85, 105),
    "muted": RGBColor(100, 116, 139),
    "line": RGBColor(203, 213, 225),
    "bg": RGBColor(246, 248, 251),
    "panel": RGBColor(255, 255, 255),
    "soft_blue": RGBColor(219, 234, 254),
    "soft_teal": RGBColor(204, 251, 241),
    "soft_amber": RGBColor(254, 243, 199),
    "soft_rose": RGBColor(252, 231, 243),
    "white": RGBColor(255, 255, 255),
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def project_stats() -> dict:
    competencies_payload = load_json(DATA_DIR / "competencies.json")
    jobs_payload = load_json(DATA_DIR / "job_profiles.json")
    evaluation_payload = load_json(DATA_DIR / "model_evaluation_report.json")
    trained_payload = evaluation_payload.get("trained_model")

    blocks = competencies_payload["blocks"]
    competencies = [comp for block in blocks for comp in block["competencies"]]

    return {
        "block_count": len(blocks),
        "competency_count": len(competencies),
        "job_count": len(jobs_payload["jobs"]),
        "base_model_name": "all-MiniLM-L6-v2",
        "base_positive": evaluation_payload["base_model"]["positive_mean"],
        "base_negative": evaluation_payload["base_model"]["negative_mean"],
        "base_margin": evaluation_payload["base_model"]["separation_margin"],
        "trained_positive": trained_payload["positive_mean"] if trained_payload else None,
        "trained_negative": trained_payload["negative_mean"] if trained_payload else None,
        "trained_margin": trained_payload["separation_margin"] if trained_payload else None,
        "has_trained_model": trained_payload is not None,
        "winner": evaluation_payload["winner"],
    }


def set_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_top_band(slide, color):
    band = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        0,
        0,
        slide_width,
        Inches(0.25),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = color
    band.line.fill.background()


def add_text(
    slide,
    text,
    left,
    top,
    width,
    height,
    *,
    size=16,
    color=None,
    bold=False,
    font="Aptos",
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color or COLORS["ink"]
    return box


def add_title(slide, title, subtitle="", accent=COLORS["blue"]):
    add_top_band(slide, accent)
    add_text(
        slide,
        title,
        Inches(0.7),
        Inches(0.5),
        Inches(10.2),
        Inches(0.55),
        size=26,
        color=COLORS["navy"],
        bold=True,
        font="Aptos Display",
    )
    if subtitle:
        add_text(
            slide,
            subtitle,
            Inches(0.72),
            Inches(1.0),
            Inches(10.6),
            Inches(0.45),
            size=12,
            color=COLORS["muted"],
        )


def add_footer(slide, text):
    add_text(
        slide,
        text,
        Inches(0.7),
        Inches(7.03),
        Inches(9.3),
        Inches(0.2),
        size=9,
        color=COLORS["muted"],
    )


def add_card(slide, left, top, width, height, title, body, accent, fill=COLORS["panel"]):
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = COLORS["line"]

    accent_bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        left,
        top,
        Inches(0.12),
        height,
    )
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = accent
    accent_bar.line.fill.background()

    add_text(
        slide,
        title,
        left + Inches(0.25),
        top + Inches(0.14),
        width - Inches(0.4),
        Inches(0.3),
        size=14,
        color=COLORS["navy"],
        bold=True,
    )
    add_text(
        slide,
        body,
        left + Inches(0.25),
        top + Inches(0.5),
        width - Inches(0.45),
        height - Inches(0.65),
        size=12,
        color=COLORS["ink"],
    )


def add_stat_card(slide, left, top, width, height, number, label, accent, fill):
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = accent
    card.line.width = Pt(1.5)

    add_text(
        slide,
        str(number),
        left,
        top + Inches(0.12),
        width,
        Inches(0.42),
        size=24,
        color=accent,
        bold=True,
        align=PP_ALIGN.CENTER,
        font="Aptos Display",
    )
    add_text(
        slide,
        label,
        left + Inches(0.1),
        top + Inches(0.62),
        width - Inches(0.2),
        Inches(0.38),
        size=11,
        color=COLORS["ink"],
        align=PP_ALIGN.CENTER,
    )


def add_bullets(slide, items, left, top, width, height, *, size=15):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = Pt(3)
    frame.margin_right = Pt(3)
    frame.margin_top = Pt(2)

    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = COLORS["ink"]
        paragraph.level = 0
        paragraph.bullet = True
        paragraph.space_after = Pt(8)
    return box


def add_step(slide, left, top, width, height, number, title, accent):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = COLORS["panel"]
    shape.line.color.rgb = COLORS["line"]

    bubble = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.OVAL,
        left + Inches(0.12),
        top + Inches(0.12),
        Inches(0.42),
        Inches(0.42),
    )
    bubble.fill.solid()
    bubble.fill.fore_color.rgb = accent
    bubble.line.fill.background()

    add_text(
        slide,
        str(number),
        left + Inches(0.12),
        top + Inches(0.2),
        Inches(0.42),
        Inches(0.18),
        size=12,
        color=COLORS["white"],
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        title,
        left + Inches(0.66),
        top + Inches(0.12),
        width - Inches(0.8),
        height - Inches(0.18),
        size=12,
        color=COLORS["ink"],
        bold=True,
    )


def add_metric_row(slide, left, top, label, base_value, trained_value):
    add_text(
        slide,
        label,
        left,
        top,
        Inches(2.1),
        Inches(0.25),
        size=12,
        color=COLORS["navy"],
        bold=True,
    )

    bar_width = Inches(2.65)
    base_w = Inches(2.65 * base_value)
    trained_w = Inches(2.65 * trained_value)

    for x, value_w, accent in [
        (left + Inches(2.2), base_w, COLORS["blue"]),
        (left + Inches(5.25), trained_w, COLORS["teal"]),
    ]:
        background = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            x,
            top + Inches(0.04),
            bar_width,
            Inches(0.16),
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RGBColor(226, 232, 240)
        background.line.fill.background()

        value_bar = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            x,
            top + Inches(0.04),
            value_w,
            Inches(0.16),
        )
        value_bar.fill.solid()
        value_bar.fill.fore_color.rgb = accent
        value_bar.line.fill.background()

    add_text(
        slide,
        f"{base_value:.4f}",
        left + Inches(2.2),
        top + Inches(0.2),
        Inches(0.8),
        Inches(0.15),
        size=10,
        color=COLORS["muted"],
    )
    add_text(
        slide,
        f"{trained_value:.4f}",
        left + Inches(5.25),
        top + Inches(0.2),
        Inches(0.8),
        Inches(0.15),
        size=10,
        color=COLORS["muted"],
    )


def build_presentation() -> None:
    stats = project_stats()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    global slide_width, slide_height
    slide_width = prs.slide_width
    slide_height = prs.slide_height

    # Slide 1
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])

    left_panel = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(0.0),
        Inches(0.0),
        Inches(3.3),
        slide_height,
    )
    left_panel.fill.solid()
    left_panel.fill.fore_color.rgb = COLORS["navy"]
    left_panel.line.fill.background()

    add_text(
        slide,
        "AISCA",
        Inches(0.65),
        Inches(0.9),
        Inches(2.1),
        Inches(0.55),
        size=28,
        color=COLORS["white"],
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "Analyse semantique pour la cartographie des competences et la recommandation de metiers",
        Inches(0.65),
        Inches(1.6),
        Inches(2.0),
        Inches(1.8),
        size=17,
        color=RGBColor(226, 232, 240),
    )
    add_text(
        slide,
        "RNCP40875 | Bloc 2\nProjet IA generative\nSoutenance professionnelle",
        Inches(0.65),
        Inches(5.6),
        Inches(2.1),
        Inches(0.9),
        size=11,
        color=RGBColor(191, 219, 254),
        bold=True,
    )

    add_text(
        slide,
        "Un moteur de recommandation de competences et de metiers base sur SBERT, avec une couche GenAI controlee et explicable.",
        Inches(3.8),
        Inches(0.95),
        Inches(8.5),
        Inches(0.95),
        size=22,
        color=COLORS["ink"],
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "Objectif: transformer des reponses libres en score interpretable, recommandations Top-3, plan d'apprentissage et bio professionnelle.",
        Inches(3.82),
        Inches(2.05),
        Inches(7.7),
        Inches(0.7),
        size=13,
        color=COLORS["muted"],
    )

    add_stat_card(
        slide,
        Inches(3.85),
        Inches(3.0),
        Inches(1.8),
        Inches(1.0),
        stats["block_count"],
        "blocs de competences",
        COLORS["blue"],
        COLORS["soft_blue"],
    )
    add_stat_card(
        slide,
        Inches(5.9),
        Inches(3.0),
        Inches(1.8),
        Inches(1.0),
        stats["competency_count"],
        "competences detaillees",
        COLORS["teal"],
        COLORS["soft_teal"],
    )
    add_stat_card(
        slide,
        Inches(7.95),
        Inches(3.0),
        Inches(1.8),
        Inches(1.0),
        stats["job_count"],
        "metiers cibles",
        COLORS["amber"],
        COLORS["soft_amber"],
    )
    add_stat_card(
        slide,
        Inches(10.0),
        Inches(3.0),
        Inches(1.95),
        Inches(1.0),
        "SBERT",
        "moteur semantique",
        COLORS["rose"],
        COLORS["soft_rose"],
    )

    add_card(
        slide,
        Inches(3.85),
        Inches(4.45),
        Inches(3.9),
        Inches(1.55),
        "Valeur business",
        "Passer d'un questionnaire libre a une restitution lisible: couverture, ecarts, metiers recommandes et plan d'action.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(7.95),
        Inches(4.45),
        Inches(4.0),
        Inches(1.55),
        "Positionnement",
        "Prototype pedagogique mais defendable: pipeline partage entre web et API, evaluation de modele, cache, logs et fallback sans dependance forte.",
        COLORS["teal"],
    )
    add_footer(slide, "AISCA | Presentation professionnelle de soutenance")

    # Slide 2
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "1. Besoin utilisateur et promesse du projet",
        "Le probleme traite et la reponse apportee par AISCA.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.75),
        Inches(3.75),
        Inches(3.8),
        "Constat",
        "Dans les metiers data et IA, les competences sont souvent exprimees en langage naturel. Les mots-cles seuls ne suffisent pas a produire une orientation fiable ou nuancee.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(4.75),
        Inches(1.75),
        Inches(3.45),
        Inches(3.8),
        "Utilisateur cible",
        "Profil en reconversion, en montee en competences ou en repositionnement. Il veut comprendre ses points forts, ses ecarts et les metiers les plus proches de son profil actuel.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(8.4),
        Inches(1.75),
        Inches(3.3),
        Inches(3.8),
        "Promesse AISCA",
        "Analyser un profil semantiquement, produire un score explicable, recommander 3 metiers coherents et generer une restitution utile sans sur-promettre la precision du modele.",
        COLORS["amber"],
    )
    add_text(
        slide,
        "Benefices clefs",
        Inches(0.85),
        Inches(5.95),
        Inches(2.0),
        Inches(0.25),
        size=15,
        color=COLORS["navy"],
        bold=True,
    )
    add_bullets(
        slide,
        [
            "Questionnaire hybride: texte libre, Likert, questions guidees",
            "Restitution interpretable par bloc et par metier",
            "Usage GenAI limite, mis en cache et decorele du coeur analytique",
        ],
        Inches(0.85),
        Inches(6.2),
        Inches(10.7),
        Inches(0.75),
        size=13,
    )
    add_footer(slide, "Fil directeur: pertinence metier, explicabilite, cout maitrise")

    # Slide 3
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "2. Perimetre fonctionnel et referentiel",
        "Ce que l'application couvre concretement aujourd'hui.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.75),
        Inches(3.5),
        Inches(4.35),
        "Questionnaire",
        "Le formulaire collecte le role actuel, l'experience, le background, un projet phare, un objectif, des outils, des methodologies et une auto-evaluation technique.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(4.5),
        Inches(1.75),
        Inches(3.25),
        Inches(4.35),
        "Referentiel embarque",
        "4 blocs de competences, 13 competences detaillees et 5 profils metiers. Le perimetre est volontairement compact pour rester demonstrable et explicable.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(7.95),
        Inches(1.75),
        Inches(3.8),
        Inches(4.35),
        "Sorties generees",
        "Score global de couverture, detail par bloc, strengths, gaps, Top-3 metiers, plan d'apprentissage, bio executive summary, exports JSON/CSV.",
        COLORS["amber"],
    )
    add_text(
        slide,
        "Metiers actuellement cibles",
        Inches(0.85),
        Inches(6.35),
        Inches(2.2),
        Inches(0.22),
        size=14,
        color=COLORS["navy"],
        bold=True,
    )
    add_text(
        slide,
        "Data Analyst | Machine Learning Engineer | Data Scientist | NLP Engineer | AI Product Lead",
        Inches(3.0),
        Inches(6.33),
        Inches(8.4),
        Inches(0.25),
        size=13,
        color=COLORS["ink"],
    )
    add_footer(slide, "Perimetre pedagogique, structure de donnees claire, usage direct en demo")

    # Slide 4
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "3. Architecture et pipeline de bout en bout",
        "Une chaine simple, partagee entre Streamlit et FastAPI.",
        COLORS["amber"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.65),
        Inches(2.7),
        Inches(1.65),
        "Frontend Streamlit",
        "Collecte des reponses, visualisations, audit des phrases, exports.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(3.75),
        Inches(1.65),
        Inches(2.7),
        Inches(1.65),
        "Pipeline partage",
        "Normalisation, structuration, enrichissement conditionnel des phrases.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(6.7),
        Inches(1.65),
        Inches(2.7),
        Inches(1.65),
        "Moteur SBERT",
        "Embeddings, similarite cosinus, scores par competence et par bloc.",
        COLORS["amber"],
    )
    add_card(
        slide,
        Inches(9.65),
        Inches(1.65),
        Inches(2.05),
        Inches(1.65),
        "API FastAPI",
        "Routes REST, contrats Pydantic, pipeline identique au front.",
        COLORS["rose"],
    )

    steps = [
        "Questionnaire hybride",
        "Preparation des phrases",
        "Embeddings SBERT",
        "Similarite cosinus",
        "Aggregation ponderee",
        "Top-3 + plan + bio",
    ]
    start_x = Inches(0.85)
    step_w = Inches(1.87)
    gap = Inches(0.14)
    for index, step in enumerate(steps, start=1):
        accent = COLORS["teal"] if index % 2 == 0 else COLORS["blue"]
        add_step(
            slide,
            start_x + (index - 1) * (step_w + gap),
            Inches(4.0),
            step_w,
            Inches(1.0),
            index,
            step,
            accent,
        )

    add_card(
        slide,
        Inches(1.1),
        Inches(5.45),
        Inches(4.8),
        Inches(1.05),
        "Formule metier",
        "Chaque competence prend la meilleure similarite observee entre les phrases utilisateur et la description de reference.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(6.15),
        Inches(5.45),
        Inches(5.0),
        Inches(1.05),
        "Pourquoi c'est defendable",
        "La GenAI enrichit la restitution mais n'est pas responsable du score coeur. Le coeur analytique reste local, tracable et explicable.",
        COLORS["teal"],
    )
    add_footer(slide, "Point fort: meme logique metier cote interface et cote API")

    # Slide 5
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "4. Demonstration des sorties utilisateur",
        "Ce que voit concretement l'utilisateur apres l'analyse.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.75),
        Inches(3.6),
        Inches(2.25),
        "Exemple de profil",
        "Data Analyst avec experience Python/SQL, projets de reporting et objectif de transition vers le Machine Learning Engineering.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(4.6),
        Inches(1.75),
        Inches(2.2),
        Inches(2.25),
        "Sorties clefs",
        "Coverage score\nDetail par bloc\nStrengths / gaps\nTop-3 metiers",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(7.0),
        Inches(1.75),
        Inches(4.7),
        Inches(2.25),
        "Valeur de restitution",
        "L'utilisateur repart avec un diagnostic interpretable et actionnable, pas seulement un label. Le score devient un support d'orientation et de discussion.",
        COLORS["amber"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(4.3),
        Inches(3.4),
        Inches(1.75),
        "Top metiers retournes",
        "1. Data Analyst\n2. Machine Learning Engineer\n3. Data Scientist",
        COLORS["blue"],
        fill=COLORS["soft_blue"],
    )
    add_card(
        slide,
        Inches(4.45),
        Inches(4.3),
        Inches(3.5),
        Inches(1.75),
        "Plan d'apprentissage",
        "Produit en 3 etapes a partir des weak blocks et des skills_to_improve. Objectif: proposer une feuille de route concise et credible.",
        COLORS["teal"],
        fill=COLORS["soft_teal"],
    )
    add_card(
        slide,
        Inches(8.2),
        Inches(4.3),
        Inches(3.5),
        Inches(1.75),
        "Bio executive summary",
        "Texte court reutilisable dans un CV, LinkedIn ou une candidature. L'IA sert ici l'experience utilisateur, pas le score.",
        COLORS["amber"],
        fill=COLORS["soft_amber"],
    )
    add_footer(slide, "La demo live peut montrer le formulaire, les graphiques et l'audit des phrases")

    # Slide 6
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "5. Evaluation du modele et posture experimentale",
        (
            "Comparer le modele de base et le modele adapte au domaine."
            if stats["has_trained_model"]
            else "Version finale: utilisation du modele local de base sans fine-tuning embarque."
        ),
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.75),
        Inches(3.75),
        Inches(4.65),
        "Protocole",
        (
            "Le script d'evaluation compare le modele de base all-MiniLM-L6-v2 et le modele entraine AISCA sur 5 paires positives et 5 paires negatives. Le critere principal retenu est la marge de separation."
            if stats["has_trained_model"]
            else "Le script d'evaluation mesure le modele de base et peut comparer un modele entraine si un essai experimental est disponible. Dans cette version finale, seul le modele local de base est conserve."
        ),
        COLORS["blue"],
    )
    if stats["has_trained_model"]:
        add_text(
            slide,
            "Comparaison observee",
            Inches(4.8),
            Inches(1.8),
            Inches(2.2),
            Inches(0.2),
            size=15,
            color=COLORS["navy"],
            bold=True,
        )
        add_text(
            slide,
            "Base",
            Inches(7.1),
            Inches(1.82),
            Inches(0.4),
            Inches(0.2),
            size=10,
            color=COLORS["blue"],
            bold=True,
        )
        add_text(
            slide,
            "Fine-tune",
            Inches(10.15),
            Inches(1.82),
            Inches(0.7),
            Inches(0.2),
            size=10,
            color=COLORS["teal"],
            bold=True,
        )
        add_metric_row(
            slide,
            Inches(4.9),
            Inches(2.45),
            "Moyenne positive",
            stats["base_positive"],
            stats["trained_positive"],
        )
        add_metric_row(
            slide,
            Inches(4.9),
            Inches(3.15),
            "Moyenne negative",
            stats["base_negative"],
            stats["trained_negative"],
        )
        add_metric_row(
            slide,
            Inches(4.9),
            Inches(3.85),
            "Marge de separation",
            stats["base_margin"],
            stats["trained_margin"],
        )
        winner_text = "modele de base" if stats["winner"] == "base_model" else "modele fine-tune"
        add_card(
            slide,
            Inches(4.85),
            Inches(4.8),
            Inches(6.0),
            Inches(1.55),
            "Conclusion analytique",
            f"Le {winner_text} reste le meilleur selon le critere retenu. C'est un point fort de la soutenance: le projet ne survend pas son IA et conserve une lecture honnete des resultats.",
            COLORS["amber"],
        )
    else:
        add_card(
            slide,
            Inches(4.85),
            Inches(1.95),
            Inches(3.0),
            Inches(1.85),
            "Modele actif",
            f"{stats['base_model_name']} est charge localement depuis models/api_downloaded. Il couvre pleinement les attendus de l'enonce.",
            COLORS["teal"],
        )
        add_card(
            slide,
            Inches(8.05),
            Inches(1.95),
            Inches(2.8),
            Inches(1.85),
            "Indicateurs",
            f"Moyenne positive: {stats['base_positive']:.4f}\nMoyenne negative: {stats['base_negative']:.4f}\nMarge: {stats['base_margin']:.4f}",
            COLORS["blue"],
        )
        add_card(
            slide,
            Inches(4.85),
            Inches(4.8),
            Inches(6.0),
            Inches(1.55),
            "Conclusion analytique",
            "Le depot final a ete simplifie pour reduire le risque: modele local de base, evaluation claire, et fine-tuning conserve seulement comme experimentation optionnelle non livree.",
            COLORS["amber"],
        )
    add_footer(slide, "Message cle: experimentation mesuree, comparaison explicite, conclusion nuancee")

    # Slide 7
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "6. Qualite logicielle, gouvernance et risques",
        "Ce qui rend le prototype demonstrable et defendable.",
        COLORS["amber"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.75),
        Inches(3.6),
        Inches(4.6),
        "Qualite logicielle",
        "Tests unitaires sur le moteur, le pipeline partage et le fallback GenAI. Smoke test API sur /health, /blocks, /job-profiles, /semantic-similarity, /analyze et /enrich.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(4.6),
        Inches(1.75),
        Inches(3.4),
        Inches(4.6),
        "Robustesse",
        "Chargement local des modeles, fonctionnement sans cle GenAI, cache applicatif, health check, traces JSON/JSONL, pipeline unique entre web et API.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(8.2),
        Inches(1.75),
        Inches(3.5),
        Inches(4.6),
        "Risques et limites",
        "Referentiel reduit, evaluation legere, gouvernance RGPD non industrialisee, persistance simple, risque de surestimer la similarite comme preuve de maitrise reelle.",
        COLORS["rose"],
    )
    add_footer(slide, "Le projet assume clairement sa frontiere entre preuve de concept et produit de production")

    # Slide 8
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "7. Roadmap et conclusion",
        "Ce que le projet prouve aujourd'hui et comment il pourrait evoluer.",
        COLORS["rose"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.8),
        Inches(3.55),
        Inches(3.95),
        "Roadmap court terme",
        "Elargir le referentiel, enrichir les profils metiers, ajouter des exemples reels, renforcer les justifications competence par competence et capter quelques cas d'usage supplementaires.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(4.55),
        Inches(1.8),
        Inches(3.55),
        Inches(3.95),
        "Roadmap moyen terme",
        "Constituer un vrai jeu d'evaluation annote, ajouter des mesures de ranking, suivre les versions de modeles et basculer vers une persistance plus robuste.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(8.3),
        Inches(1.8),
        Inches(3.4),
        Inches(3.95),
        "Conclusion",
        "AISCA valide la faisabilite d'un moteur de cartographie des competences semantique, explicable et demo-ready, pertinent pour des trajectoires data et IA.",
        COLORS["amber"],
    )

    quote = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(1.1),
        Inches(6.05),
        Inches(10.2),
        Inches(0.8),
    )
    quote.fill.solid()
    quote.fill.fore_color.rgb = COLORS["navy"]
    quote.line.fill.background()
    add_text(
        slide,
        "A retenir: la vraie valeur d'AISCA n'est pas un score isole, mais une chaine complete, explicable et reutilisable entre collecte, analyse et restitution.",
        Inches(1.35),
        Inches(6.27),
        Inches(9.7),
        Inches(0.28),
        size=15,
        color=COLORS["white"],
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, "Fin | Questions possibles: pourquoi SBERT ? pourquoi le modele de base gagne ? quelles suites en production ?")

    prs.save(OUTPUT_PPTX)

    notes = """# AISCA - notes de soutenance pro

## Slide 1 - Ouverture
- AISCA est un prototype de cartographie des competences dans les metiers data et IA.
- Le projet transforme des reponses libres en score interpretable, recommandations Top-3 et restitution actionnable.
- La promesse centrale est une chaine complete et explicable, pas une IA opaque.

## Slide 2 - Besoin utilisateur
- Le probleme traite est simple: les competences sont souvent decrites en langage naturel, de facon heterogene.
- Un systeme par mots-cles serait trop fragile.
- AISCA propose une lecture semantique plus robuste, orientee usage et orientation metier.

## Slide 3 - Perimetre fonctionnel
- Le referentiel reste compact mais coherent: 4 blocs, 13 competences, 5 metiers.
- Le questionnaire combine texte libre, auto-evaluation et informations de contexte.
- Les sorties sont concretes: score, details, gaps, recommandations, plan et bio.

## Slide 4 - Architecture et pipeline
- L'architecture separe bien interface, pipeline, moteur et API.
- Point important a souligner: Streamlit et FastAPI partagent exactement le meme pipeline.
- La GenAI est limitee a l'enrichissement conditionnel et a la restitution finale.

## Slide 5 - Demonstration
- Montrer que l'utilisateur ne recoit pas seulement un metier, mais un diagnostic lisible.
- Le plan d'apprentissage et la bio rendent la solution plus utile en contexte reel.
- C'est une vraie valeur de restitution, pas seulement un moteur de score.

## Slide 6 - Evaluation du modele
- C'est une slide cle pour la credibilite.
- Si la comparaison historique existe, montrer que le modele de base reste le plus stable.
- Sinon, expliquer que la version finale conserve volontairement le modele local de base.

## Slide 7 - Qualite et risques
- Le projet est demonstrable: tests, smoke test API, fallback, cache et health check.
- En meme temps, il reconnait ses limites: taille du referentiel, RGPD, persistance simple, evaluation legere.

## Slide 8 - Conclusion
- AISCA prouve la faisabilite technique d'un moteur semantique utile et explicable.
- La suite logique serait d'elargir les donnees, renforcer l'evaluation et durcir la gouvernance.
- La force du projet est la coherence bout en bout.
"""
    OUTPUT_NOTES.write_text(notes, encoding="utf-8")


if __name__ == "__main__":
    build_presentation()
