from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "deliverables" / "presentation"
OUTPUT_PDF = OUTPUT_DIR / "AISCA_repartition_binome_et_script.pdf"


def add_page_number(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(19.2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def heading(text: str, style: ParagraphStyle):
    return Paragraph(text, style)


def body(text: str, style: ParagraphStyle):
    return Paragraph(text, style)


def bullet_items(items: list[str], style: ParagraphStyle):
    elements = []
    for item in items:
        elements.append(Paragraph(f"• {item}", style))
        elements.append(Spacer(1, 0.12 * cm))
    return elements


def build_pdf() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleAISCA",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#143642"),
        spaceAfter=18,
    )
    subtitle_style = ParagraphStyle(
        "SubtitleAISCA",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#4F6D7A"),
        spaceAfter=20,
    )
    section_style = ParagraphStyle(
        "SectionAISCA",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#143642"),
        spaceBefore=10,
        spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "BodyAISCA",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15,
        spaceAfter=6,
    )
    bullet_style = ParagraphStyle(
        "BulletAISCA",
        parent=body_style,
        leftIndent=10,
        firstLineIndent=0,
        spaceAfter=2,
    )

    story = [
        Spacer(1, 1.5 * cm),
        heading("AISCA", title_style),
        body("Repartition des taches a 2, plan de soutenance et script oral", subtitle_style),
        body(
            "Document de support pour preparer la presentation du projet AISCA en binome. "
            "Le contenu ci-dessous est directement exploitable pour repartir les responsabilites, "
            "structurer les slides et repeter la soutenance.",
            body_style,
        ),
        Spacer(1, 0.5 * cm),
        heading("1. Repartition du projet a 2", section_style),
    ]

    story.extend(
        bullet_items(
            [
                "Personne 1 : moteur semantique, referentiel de competences, SBERT, similarite cosinus, scoring pondere, Top-3 metiers, logique de matching.",
                "Personne 2 : interface Streamlit, API FastAPI, integration GenAI, cache, exports, audit des resultats, experience utilisateur.",
                "Travail commun : tests, README, slides, repetition orale, limites du projet, ameliorations futures, reponses aux questions du jury.",
            ],
            bullet_style,
        )
    )

    story.append(heading("2. Repartition pendant la soutenance", section_style))
    story.extend(
        bullet_items(
            [
                "Personne 1 ouvre la presentation : contexte, besoin, objectif du projet, architecture globale, moteur semantique et formule de score.",
                "Personne 2 enchaine sur la demonstration : questionnaire hybride, interface, API, GenAI controlee, cache, visualisations et exports.",
                "Conclusion partagee : resultats, limites, valeur du prototype, pistes d'amelioration et reponse aux questions du jury.",
            ],
            bullet_style,
        )
    )

    story.append(heading("3. Repartition slide par slide", section_style))
    story.extend(
        bullet_items(
            [
                "Slide 1 - Titre du projet, contexte RNCP, promesse du produit : Personne 1.",
                "Slide 2 - Probleme metier et objectif d'AISCA : Personne 1.",
                "Slide 3 - Questionnaire, collecte des donnees et structure du referentiel : Personne 2.",
                "Slide 4 - Moteur NLP : SBERT local, similarite cosinus, scoring pondere : Personne 1.",
                "Slide 5 - Mini-RAG, GenAI controlee, cache et API : Personne 2.",
                "Slide 6 - Demonstration de l'application et lecture des resultats : Personne 2.",
                "Slide 7 - Evaluation, tests, robustesse et validation du prototype : Personne 1.",
                "Slide 8 - Limites, risques, ameliorations futures et conclusion : partage a deux.",
            ],
            bullet_style,
        )
    )

    story.append(PageBreak())
    story.append(heading("4. Script oral court - version 5 minutes", section_style))
    story.append(
        body(
            "<b>0:00 - 0:40 | Personne 1</b><br/>"
            "Bonjour. Nous allons vous presenter AISCA, un prototype d'analyse semantique "
            "des competences et de recommandation de metiers. L'objectif est de transformer "
            "des reponses libres en un score interpretable, des Top-3 metiers et des sorties "
            "GenAI controlees.",
            body_style,
        )
    )
    story.append(
        body(
            "<b>0:40 - 1:30 | Personne 1</b><br/>"
            "Le coeur du systeme repose sur un referentiel de competences structure par blocs. "
            "Nous utilisons SBERT en local pour encoder a la fois les reponses utilisateur "
            "et les competences du referentiel, puis nous calculons la similarite cosinus. "
            "Nous agregeons ensuite ces scores dans une formule ponderee afin d'obtenir "
            "un score global de couverture.",
            body_style,
        )
    )
    story.append(
        body(
            "<b>1:30 - 2:20 | Personne 2</b><br/>"
            "Cote produit, nous avons cree un questionnaire hybride avec texte libre, "
            "questions guidees, sliders Likert, choix multiples et cases a cocher. "
            "L'utilisateur peut decrire son experience, ses projets, ses objectifs et ses "
            "outils, ce qui permet d'obtenir une analyse plus contextuelle que de simples notes numeriques.",
            body_style,
        )
    )
    story.append(
        body(
            "<b>2:20 - 3:15 | Personne 2</b><br/>"
            "La GenAI n'est pas responsable du score. Elle est utilisee de facon limitee pour "
            "enrichir les phrases trop courtes, produire un plan d'apprentissage et generer "
            "une bio professionnelle. Nous avons ajoute un cache pour limiter les appels et "
            "respecter les contraintes du free tier.",
            body_style,
        )
    )
    story.append(
        body(
            "<b>3:15 - 4:10 | Personne 2</b><br/>"
            "Dans l'interface, nous affichons le score global, les scores par bloc, les "
            "Top-3 metiers recommandes, les competences fortes, les gaps prioritaires et "
            "une vue d'audit qui montre les preuves textuelles utilisees par le moteur.",
            body_style,
        )
    )
    story.append(
        body(
            "<b>4:10 - 5:00 | Personne 1</b><br/>"
            "Ce projet montre donc une chaine complete : collecte, NLP semantique, scoring, "
            "recommandation, API, interface et GenAI controlee. Les limites principales sont "
            "la taille encore reduite du referentiel, une evaluation legere et une gouvernance "
            "non industrialisee. En conclusion, AISCA est un prototype defendable et coherent "
            "avec les objectifs du brief.",
            body_style,
        )
    )

    story.append(heading("5. Script oral detaille - version 10 minutes", section_style))
    story.extend(
        bullet_items(
            [
                "Minute 0 a 1 : contexte, besoin metier, objectif du projet, valeur apportee par AISCA.",
                "Minute 1 a 2.5 : structure du referentiel, blocs de competences, profils metier, logique de matching semantique.",
                "Minute 2.5 a 4 : SBERT local, similarite cosinus, formule de scoring ponderee, Top-3 metiers.",
                "Minute 4 a 5.5 : questionnaire hybride, structure des donnees, stockage JSON, pipeline commun entre Streamlit et FastAPI.",
                "Minute 5.5 a 7 : GenAI controlee, cache, enrichissement conditionnel, plan de progression, bio professionnelle.",
                "Minute 7 a 8.5 : demonstration de l'application, lecture des graphes, audit des preuves textuelles, interpretation des recommandations.",
                "Minute 8.5 a 10 : tests, evaluation, limites, risques, ameliorations futures, conclusion.",
            ],
            bullet_style,
        )
    )

    story.append(heading("6. Questions du jury - qui repond a quoi", section_style))
    story.extend(
        bullet_items(
            [
                "Personne 1 repond prioritairement aux questions sur SBERT, embeddings, similarite cosinus, scoring, choix du referentiel et logique de recommendation.",
                "Personne 2 repond prioritairement aux questions sur Streamlit, API, structure du questionnaire, GenAI, cache, tests et experience utilisateur.",
                "Sur les limites, les deux doivent etre alignes : referentiel encore petit, evaluation non industrielle, persistance simple, gouvernance RGPD minimale.",
            ],
            bullet_style,
        )
    )

    story.append(heading("7. Conseil final de repartition", section_style))
    story.append(
        body(
            "La meilleure impression devant le jury est obtenue si chaque personne a un territoire "
            "clair, tout en montrant que le binome comprend l'ensemble de la chaine. L'ideal est donc : "
            "Personne 1 = moteur et logique analytique ; Personne 2 = produit, integration et demonstration ; "
            "conclusion partagee par les deux.",
            body_style,
        )
    )

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="AISCA - Repartition binome et script de soutenance",
        author="OpenAI Codex",
    )
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return OUTPUT_PDF


if __name__ == "__main__":
    output = build_pdf()
    print(output)
