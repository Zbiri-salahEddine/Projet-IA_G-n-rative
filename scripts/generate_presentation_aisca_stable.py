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
OUTPUT_PPTX = OUTPUT_DIR / "AISCA_presentation_stable_wide.pptx"
OUTPUT_NOTES = OUTPUT_DIR / "AISCA_presentation_stable_wide_notes.md"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

COLORS = {
    "navy": RGBColor(20, 33, 61),
    "blue": RGBColor(37, 99, 235),
    "teal": RGBColor(13, 148, 136),
    "gold": RGBColor(217, 119, 6),
    "rose": RGBColor(190, 24, 93),
    "bg": RGBColor(248, 250, 252),
    "panel": RGBColor(255, 255, 255),
    "line": RGBColor(203, 213, 225),
    "text": RGBColor(31, 41, 55),
    "muted": RGBColor(100, 116, 139),
    "white": RGBColor(255, 255, 255),
    "soft_blue": RGBColor(219, 234, 254),
    "soft_teal": RGBColor(204, 251, 241),
    "soft_gold": RGBColor(254, 243, 199),
    "soft_rose": RGBColor(252, 231, 243),
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def stats() -> dict:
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
        "base_margin": evaluation_payload["base_model"]["separation_margin"],
        "base_positive": evaluation_payload["base_model"]["positive_mean"],
        "trained_margin": trained_payload["separation_margin"] if trained_payload else None,
        "trained_positive": trained_payload["positive_mean"] if trained_payload else None,
        "has_trained_model": trained_payload is not None,
        "winner": evaluation_payload["winner"],
    }


def set_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_band(slide, color):
    band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, SLIDE_W, Inches(0.22))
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
    font="Calibri",
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color or COLORS["text"]
    return box


def add_title(slide, title, subtitle, accent):
    add_band(slide, accent)
    add_text(
        slide,
        title,
        Inches(0.7),
        Inches(0.48),
        Inches(9.8),
        Inches(0.45),
        size=24,
        color=COLORS["navy"],
        bold=True,
        font="Calibri",
    )
    add_text(
        slide,
        subtitle,
        Inches(0.72),
        Inches(0.95),
        Inches(10.8),
        Inches(0.35),
        size=11,
        color=COLORS["muted"],
    )


def add_footer(slide, text):
    add_text(
        slide,
        text,
        Inches(0.7),
        Inches(7.02),
        Inches(10.2),
        Inches(0.18),
        size=9,
        color=COLORS["muted"],
    )


def add_card(slide, left, top, width, height, title, body, accent, fill=COLORS["panel"]):
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = COLORS["line"]

    accent_bar = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left, top, Inches(0.1), height)
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = accent
    accent_bar.line.fill.background()

    add_text(
        slide,
        title,
        left + Inches(0.22),
        top + Inches(0.12),
        width - Inches(0.35),
        Inches(0.22),
        size=13,
        color=COLORS["navy"],
        bold=True,
    )
    add_text(
        slide,
        body,
        left + Inches(0.22),
        top + Inches(0.42),
        width - Inches(0.4),
        height - Inches(0.55),
        size=11,
        color=COLORS["text"],
    )


def add_stat(slide, left, top, number, label, accent, fill):
    add_card(slide, left, top, Inches(1.9), Inches(1.0), "", "", accent, fill)
    add_text(
        slide,
        str(number),
        left,
        top + Inches(0.12),
        Inches(1.9),
        Inches(0.28),
        size=22,
        color=accent,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        label,
        left + Inches(0.08),
        top + Inches(0.55),
        Inches(1.74),
        Inches(0.28),
        size=10,
        color=COLORS["text"],
        align=PP_ALIGN.CENTER,
    )


def add_bullets(slide, items, left, top, width, height, size=12):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for idx, item in enumerate(items):
        p = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        p.text = item
        p.bullet = True
        p.font.name = "Calibri"
        p.font.size = Pt(size)
        p.font.color.rgb = COLORS["text"]
        p.space_after = Pt(6)
    return box


def add_step(slide, left, top, title, accent):
    width = Inches(2.35)
    height = Inches(0.9)
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = COLORS["panel"]
    card.line.color.rgb = COLORS["line"]

    bubble = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, left + Inches(0.1), top + Inches(0.18), Inches(0.36), Inches(0.36))
    bubble.fill.solid()
    bubble.fill.fore_color.rgb = accent
    bubble.line.fill.background()

    add_text(
        slide,
        title,
        left + Inches(0.58),
        top + Inches(0.16),
        Inches(1.6),
        Inches(0.42),
        size=11,
        color=COLORS["text"],
        bold=True,
    )


def add_metric_bar(slide, left, top, label, base_value, trained_value):
    add_text(
        slide,
        label,
        left,
        top,
        Inches(2.3),
        Inches(0.2),
        size=11,
        color=COLORS["navy"],
        bold=True,
    )
    base_x = left + Inches(2.45)
    trained_x = left + Inches(5.65)
    bar_w = Inches(2.55)

    for x, value, color in [
        (base_x, base_value, COLORS["blue"]),
        (trained_x, trained_value, COLORS["teal"]),
    ]:
        bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, x, top + Inches(0.02), bar_w, Inches(0.16))
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLORS["line"]
        bg.line.fill.background()

        fg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, x, top + Inches(0.02), Inches(2.55 * value), Inches(0.16))
        fg.fill.solid()
        fg.fill.fore_color.rgb = color
        fg.line.fill.background()

    add_text(
        slide,
        f"{base_value:.4f}",
        base_x,
        top + Inches(0.2),
        Inches(0.7),
        Inches(0.15),
        size=9,
        color=COLORS["muted"],
    )
    add_text(
        slide,
        f"{trained_value:.4f}",
        trained_x,
        top + Inches(0.2),
        Inches(0.7),
        Inches(0.15),
        size=9,
        color=COLORS["muted"],
    )


def validate_layout(prs: Presentation) -> None:
    for slide_index, slide in enumerate(prs.slides, start=1):
        for shape_index, shape in enumerate(slide.shapes, start=1):
            if shape.left < 0 or shape.top < 0:
                raise ValueError(f"Negative position on slide {slide_index}, shape {shape_index}")
            if shape.left + shape.width > prs.slide_width:
                raise ValueError(f"Width overflow on slide {slide_index}, shape {shape_index}")
            if shape.top + shape.height > prs.slide_height:
                raise ValueError(f"Height overflow on slide {slide_index}, shape {shape_index}")


def build_presentation() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    project = stats()

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # Slide 1
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_band(slide, COLORS["blue"])

    add_text(
        slide,
        "AISCA",
        Inches(0.8),
        Inches(0.7),
        Inches(4.0),
        Inches(0.5),
        size=28,
        color=COLORS["navy"],
        bold=True,
    )
    add_text(
        slide,
        "Analyse semantique pour la cartographie des competences et la recommandation de metiers",
        Inches(0.82),
        Inches(1.3),
        Inches(7.0),
        Inches(0.7),
        size=17,
        color=COLORS["text"],
        bold=True,
    )
    add_text(
        slide,
        "Presentation stable widescreen 16:9 | Projet RNCP40875 Bloc 2",
        Inches(0.84),
        Inches(2.05),
        Inches(5.2),
        Inches(0.25),
        size=11,
        color=COLORS["muted"],
    )

    add_card(
        slide,
        Inches(0.8),
        Inches(3.0),
        Inches(5.25),
        Inches(1.85),
        "Pitch",
        "AISCA transforme des reponses libres en score interpretable, recommandations Top-3 et plan d'action. Le coeur analytique repose sur SBERT et la similarite cosinus, avec une couche GenAI strictement controlee.",
        COLORS["blue"],
    )
    add_stat(slide, Inches(6.45), Inches(1.15), project["block_count"], "blocs", COLORS["blue"], COLORS["soft_blue"])
    add_stat(slide, Inches(8.55), Inches(1.15), project["competency_count"], "competences", COLORS["teal"], COLORS["soft_teal"])
    add_stat(slide, Inches(10.65), Inches(1.15), project["job_count"], "metiers", COLORS["gold"], COLORS["soft_gold"])
    add_card(
        slide,
        Inches(6.45),
        Inches(2.55),
        Inches(5.7),
        Inches(2.3),
        "Valeur cle",
        "Le projet ne se limite pas a un label. Il relie collecte, moteur semantique, API, visualisation, recommandations et restitution finale dans une chaine coherentement explicable.",
        COLORS["teal"],
    )
    add_footer(slide, "AISCA | Version stable et large pour soutenance")

    # Slide 2
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(slide, "1. Besoin et objectifs", "Pourquoi AISCA existe et ce que le projet doit demontrer.", COLORS["teal"])
    add_card(
        slide,
        Inches(0.8),
        Inches(1.65),
        Inches(4.0),
        Inches(4.8),
        "Probleme traite",
        "Dans les metiers data et IA, les competences sont souvent decrites en langage naturel, avec des formulations heterogenes. Un systeme base sur les seuls mots-cles ne permet pas une lecture robuste du profil.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(5.05),
        Inches(1.65),
        Inches(3.45),
        Inches(4.8),
        "Objectifs",
        "1. Collecter un profil riche.\n2. Comparer semantiquement ce profil a un referentiel.\n3. Produire un score explicable.\n4. Recommander 3 metiers coherents.\n5. Generer une restitution utile.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(8.75),
        Inches(1.65),
        Inches(3.8),
        Inches(4.8),
        "Promesse utilisateur",
        "Permettre a un profil en reconversion ou en montee en competences d'identifier ses forces, ses ecarts et les trajectoires metier les plus proches, avec un cout et une complexite maitrises.",
        COLORS["gold"],
    )
    add_footer(slide, "Message cle: orientation interpretable plutot qu'automatisation opaque")

    # Slide 3
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(slide, "2. Architecture et perimetre", "Un prototype demonstrable, avec separation claire des responsabilites.", COLORS["gold"])
    add_card(slide, Inches(0.8), Inches(1.7), Inches(2.85), Inches(2.0), "Frontend", "Streamlit pour la saisie, les graphiques, l'audit des phrases et l'export.", COLORS["blue"])
    add_card(slide, Inches(3.95), Inches(1.7), Inches(2.85), Inches(2.0), "Pipeline", "Preparation, normalisation, enrichissement conditionnel et orchestration partagee.", COLORS["teal"])
    add_card(slide, Inches(7.1), Inches(1.7), Inches(2.85), Inches(2.0), "Moteur", "Embeddings SBERT, similarite cosinus, scoring pondere, Top-3 metiers.", COLORS["gold"])
    add_card(slide, Inches(10.25), Inches(1.7), Inches(2.05), Inches(2.0), "API", "FastAPI, modeles Pydantic, endpoints de test et d'integration.", COLORS["rose"])
    add_card(
        slide,
        Inches(0.8),
        Inches(4.15),
        Inches(5.9),
        Inches(1.95),
        "Referentiel embarque",
        "4 blocs de competences, 13 competences detaillees et 5 metiers cibles. Le perimetre est volontairement compact pour rester lisible, demonstrable et evaluable.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(6.95),
        Inches(4.15),
        Inches(5.35),
        Inches(1.95),
        "Sorties fonctionnelles",
        "Score global, detail par bloc, strengths, gaps, Top-3 metiers, plan d'apprentissage, bio executive summary et exports JSON/CSV.",
        COLORS["teal"],
    )
    add_footer(slide, "Perimetre stable, compatible demo web et exposition API")

    # Slide 4
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(slide, "3. Pipeline d'analyse", "Une chaine simple, stable et explicable de bout en bout.", COLORS["blue"])

    add_step(slide, Inches(0.8), Inches(1.85), "Questionnaire hybride", COLORS["blue"])
    add_step(slide, Inches(3.35), Inches(1.85), "Preparation des phrases", COLORS["teal"])
    add_step(slide, Inches(5.9), Inches(1.85), "Embeddings SBERT", COLORS["blue"])
    add_step(slide, Inches(8.45), Inches(1.85), "Similarite cosinus", COLORS["teal"])
    add_step(slide, Inches(10.15), Inches(1.85), "Aggregation ponderee", COLORS["blue"])

    add_card(
        slide,
        Inches(0.8),
        Inches(3.25),
        Inches(4.0),
        Inches(2.45),
        "Formule de lecture",
        "Chaque competence retient la meilleure similarite observee entre les phrases utilisateur et le texte de reference. Les scores sont ensuite moyens par bloc et ponderes globalement.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(5.05),
        Inches(3.25),
        Inches(3.55),
        Inches(2.45),
        "Restitution",
        "Le systeme retourne un score global, le detail par bloc, des ecarts prioritaires, des forces detectees et les 3 metiers les plus proches.",
        COLORS["teal"],
    )
    add_card(
        slide,
        Inches(8.85),
        Inches(3.25),
        Inches(3.4),
        Inches(2.45),
        "GenAI controlee",
        "La GenAI n'est pas responsable du score. Elle sert seulement a enrichir les phrases trop courtes et a produire le plan et la bio finale.",
        COLORS["gold"],
    )
    add_footer(slide, "Point cle: score analytique local, GenAI limitee et non centrale")

    # Slide 5
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(slide, "4. Ce que voit l'utilisateur", "Une sortie lisible, actionnable et exploitable en demonstration.", COLORS["teal"])
    add_card(
        slide,
        Inches(0.8),
        Inches(1.65),
        Inches(3.0),
        Inches(2.0),
        "Score global",
        "Vision rapide du niveau de couverture semantique du profil.",
        COLORS["blue"],
        fill=COLORS["soft_blue"],
    )
    add_card(
        slide,
        Inches(4.05),
        Inches(1.65),
        Inches(3.0),
        Inches(2.0),
        "Detail par bloc",
        "Lecture plus fine des points forts et des axes de progression.",
        COLORS["teal"],
        fill=COLORS["soft_teal"],
    )
    add_card(
        slide,
        Inches(7.3),
        Inches(1.65),
        Inches(2.45),
        Inches(2.0),
        "Top-3 metiers",
        "Classement des profils les plus proches du resultat observe.",
        COLORS["gold"],
        fill=COLORS["soft_gold"],
    )
    add_card(
        slide,
        Inches(10.0),
        Inches(1.65),
        Inches(2.25),
        Inches(2.0),
        "Audit",
        "Vue des phrases originales et enrichies pour expliquer le traitement.",
        COLORS["rose"],
        fill=COLORS["soft_rose"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(4.05),
        Inches(5.65),
        Inches(2.05),
        "Plan d'apprentissage",
        "Genere en 3 etapes a partir des weak blocks et des competences a renforcer. L'objectif est de proposer une feuille de route concise et credible.",
        COLORS["blue"],
    )
    add_card(
        slide,
        Inches(6.7),
        Inches(4.05),
        Inches(5.55),
        Inches(2.05),
        "Bio executive summary",
        "Texte court reutilisable pour un CV, LinkedIn ou une candidature. L'IA sert ici la restitution finale et pas le calcul du score.",
        COLORS["teal"],
    )
    add_footer(slide, "La valeur vient de la qualite de restitution autant que du moteur")

    # Slide 6
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(
        slide,
        "5. Evaluation du modele",
        (
            "Comparer le modele de base et le modele entraine AISCA."
            if project["has_trained_model"]
            else "Version finale: depot simplifie autour du modele SBERT local de base."
        ),
        COLORS["gold"],
    )
    add_card(
        slide,
        Inches(0.8),
        Inches(1.65),
        Inches(3.75),
        Inches(4.75),
        "Protocole",
        (
            "Le script d'evaluation compare le modele de base et le modele entraine sur 5 paires positives et 5 paires negatives. Le critere central retenu est la marge de separation."
            if project["has_trained_model"]
            else "Le script d'evaluation conserve le modele de base comme reference et peut comparer un modele entraine si un essai experimental est present. Dans cette version finale, seul le modele de base est embarque."
        ),
        COLORS["blue"],
    )
    if project["has_trained_model"]:
        add_text(slide, "Base", Inches(7.2), Inches(1.72), Inches(0.4), Inches(0.15), size=10, color=COLORS["blue"], bold=True)
        add_text(slide, "Fine-tune", Inches(10.35), Inches(1.72), Inches(0.7), Inches(0.15), size=10, color=COLORS["teal"], bold=True)
        add_metric_bar(slide, Inches(4.95), Inches(2.3), "Moyenne positive", project["base_positive"], project["trained_positive"])
        add_metric_bar(slide, Inches(4.95), Inches(3.1), "Marge de separation", project["base_margin"], project["trained_margin"])
        winner = "modele de base" if project["winner"] == "base_model" else "modele fine-tune"
        add_card(
            slide,
            Inches(4.95),
            Inches(4.2),
            Inches(7.3),
            Inches(2.2),
            "Conclusion analytique",
            f"Le {winner} reste le meilleur selon le critere retenu. C'est un point fort pour la soutenance: le projet mesure, compare et retient une conclusion nuancee au lieu de survendre le fine-tuning.",
            COLORS["teal"],
        )
    else:
        add_card(
            slide,
            Inches(4.95),
            Inches(1.75),
            Inches(3.15),
            Inches(1.95),
            "Modele actif",
            f"{project['base_model_name']} est charge localement depuis models/api_downloaded. Aucun modele fine-tune n'est necessaire pour respecter l'enonce.",
            COLORS["teal"],
        )
        add_card(
            slide,
            Inches(8.35),
            Inches(1.75),
            Inches(3.9),
            Inches(1.95),
            "Indicateurs gardes",
            f"Moyenne positive: {project['base_positive']:.4f}\nMarge de separation: {project['base_margin']:.4f}",
            COLORS["gold"],
        )
        add_card(
            slide,
            Inches(4.95),
            Inches(4.2),
            Inches(7.3),
            Inches(2.2),
            "Conclusion analytique",
            "Le depot final est volontairement simplifie: SBERT local, similarite cosinus, score par blocs et evaluation du modele de base. Le fine-tuning reste une experimentation optionnelle, non embarquee.",
            COLORS["teal"],
        )
    add_footer(slide, "Posture experimentale honnete = point fort de credibilite")

    # Slide 7
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, COLORS["bg"])
    add_title(slide, "6. Limites, roadmap et conclusion", "Ce que le projet prouve aujourd'hui et ce qu'il reste a renforcer.", COLORS["rose"])
    add_card(
        slide,
        Inches(0.8),
        Inches(1.7),
        Inches(3.8),
        Inches(4.5),
        "Limites",
        "Referentiel encore reduit, evaluation legere, persistance simple, gouvernance et RGPD non industrialises. Le prototype reste un demonstrateur et non un outil de certification.",
        COLORS["rose"],
    )
    add_card(
        slide,
        Inches(4.8),
        Inches(1.7),
        Inches(3.65),
        Inches(4.5),
        "Ameliorations",
        "Elargir les competences et les metiers, construire un vrai jeu annote, ajouter des mesures de ranking, renforcer l'explicabilite et la securite applicative.",
        COLORS["gold"],
    )
    add_card(
        slide,
        Inches(8.7),
        Inches(1.7),
        Inches(3.55),
        Inches(4.5),
        "Conclusion",
        "AISCA valide la faisabilite d'une chaine semantique explicable, utile pour orienter des profils data et IA. La force du projet est sa coherence bout en bout.",
        COLORS["teal"],
    )
    add_footer(slide, "Message final: preuve de concept solide, lisible et defendable")

    validate_layout(prs)
    prs.save(OUTPUT_PPTX)
    Presentation(str(OUTPUT_PPTX))

    notes = """# AISCA - notes widescreen stables

## Slide 1
- Ouvrir avec le pitch et rappeler le cadre RNCP.
- Mettre en avant la chaine complete plutot qu'un simple modele.

## Slide 2
- Expliquer pourquoi les mots-cles ne suffisent pas.
- Revenir sur les 5 objectifs concrets du projet.

## Slide 3
- Presenter clairement la separation frontend / pipeline / moteur / API.
- Rappeler les sorties fonctionnelles attendues.

## Slide 4
- Decrire les etapes du pipeline en une phrase chacune.
- Insister sur le fait que la GenAI ne pilote pas le score.

## Slide 5
- Montrer la valeur utilisateur: score, blocs, Top-3, plan, bio.
- Dire que la restitution finale est actionnable.

## Slide 6
- Si une comparaison historique est disponible, rappeler que le modele de base reste gagnant.
- Sinon, expliquer que la version finale utilise volontairement le modele local de base.

## Slide 7
- Assumer les limites.
- Finir sur la coherence bout en bout et les evolutions possibles.
"""
    OUTPUT_NOTES.write_text(notes, encoding="utf-8")


if __name__ == "__main__":
    build_presentation()
