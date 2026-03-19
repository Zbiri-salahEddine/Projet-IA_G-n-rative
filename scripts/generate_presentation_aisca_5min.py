from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "deliverables" / "presentation"
OUTPUT_PPTX = OUTPUT_DIR / "AISCA_presentation_5min.pptx"
OUTPUT_NOTES = OUTPUT_DIR / "AISCA_presentation_5min_notes.md"


COLORS = {
    "navy": RGBColor(16, 37, 66),
    "blue": RGBColor(37, 99, 235),
    "teal": RGBColor(13, 148, 136),
    "gold": RGBColor(217, 119, 6),
    "red": RGBColor(185, 28, 28),
    "slate": RGBColor(71, 85, 105),
    "text": RGBColor(30, 41, 59),
    "muted": RGBColor(100, 116, 139),
    "bg": RGBColor(245, 247, 250),
    "white": RGBColor(255, 255, 255),
    "line": RGBColor(203, 213, 225),
    "green": RGBColor(22, 163, 74),
}


def set_slide_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_top_band(slide, accent=COLORS["teal"]):
    band = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, slide_width, Inches(0.32)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = accent
    band.line.fill.background()


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(8.8), Inches(0.7))
    frame = title_box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.name = "Aptos Display"
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = COLORS["navy"]

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.62), Inches(1.15), Inches(8.3), Inches(0.45))
        sub_frame = sub_box.text_frame
        sub_frame.word_wrap = True
        p = sub_frame.paragraphs[0]
        run = p.add_run()
        run.text = subtitle
        run.font.name = "Aptos"
        run.font.size = Pt(12)
        run.font.color.rgb = COLORS["muted"]


def add_footer(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(8.2), Inches(0.25))
    frame = box.text_frame
    p = frame.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.name = "Aptos"
    run.font.size = Pt(9)
    run.font.color.rgb = COLORS["muted"]


def add_bullets(slide, items, left, top, width, height, level0_size=19, bullet_size=16):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = Pt(4)
    frame.margin_right = Pt(4)
    frame.margin_top = Pt(3)

    for index, item in enumerate(items):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Aptos"
        p.font.size = Pt(bullet_size if index else level0_size)
        p.font.color.rgb = COLORS["text"]
        p.space_after = Pt(9)
        if index:
            p.bullet = True
    return box


def add_text_block(slide, text, left, top, width, height, size=16, color=None, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color or COLORS["text"]
    return box


def add_card(slide, left, top, width, height, title, body, accent):
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = COLORS["white"]
    card.line.color.rgb = COLORS["line"]

    accent_box = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left, top, Inches(0.12), height)
    accent_box.fill.solid()
    accent_box.fill.fore_color.rgb = accent
    accent_box.line.fill.background()

    add_text_block(slide, title, left + Inches(0.22), top + Inches(0.12), width - Inches(0.35), Inches(0.35), size=15, color=COLORS["navy"], bold=True)
    add_text_block(slide, body, left + Inches(0.22), top + Inches(0.48), width - Inches(0.35), height - Inches(0.56), size=12, color=COLORS["text"])


def add_stat_card(slide, left, top, width, height, number, label, accent):
    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = COLORS["white"]
    card.line.color.rgb = accent
    card.line.width = Pt(1.5)

    add_text_block(slide, number, left, top + Inches(0.12), width, Inches(0.45), size=24, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text_block(slide, label, left + Inches(0.1), top + Inches(0.58), width - Inches(0.2), Inches(0.45), size=11, color=COLORS["text"], align=PP_ALIGN.CENTER)


def add_pipeline_step(slide, left, top, width, height, number, title, accent):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = COLORS["white"]
    shape.line.color.rgb = COLORS["line"]

    bubble = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, left + Inches(0.12), top + Inches(0.12), Inches(0.36), Inches(0.36))
    bubble.fill.solid()
    bubble.fill.fore_color.rgb = accent
    bubble.line.fill.background()

    add_text_block(slide, str(number), left + Inches(0.12), top + Inches(0.18), Inches(0.36), Inches(0.2), size=12, color=COLORS["white"], bold=True, align=PP_ALIGN.CENTER)
    add_text_block(slide, title, left + Inches(0.58), top + Inches(0.14), width - Inches(0.72), height - Inches(0.22), size=13, color=COLORS["text"], bold=True)


def add_metric_row(slide, left, top, label, base_value, trained_value):
    add_text_block(slide, label, left, top, Inches(2.1), Inches(0.25), size=12, color=COLORS["navy"], bold=True)

    base_bar_width = Inches(3.0 * base_value)
    trained_bar_width = Inches(3.0 * trained_value)

    base_bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left + Inches(2.2), top + Inches(0.03), Inches(3.0), Inches(0.16))
    base_bg.fill.solid()
    base_bg.fill.fore_color.rgb = RGBColor(226, 232, 240)
    base_bg.line.fill.background()
    base_bar = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left + Inches(2.2), top + Inches(0.03), base_bar_width, Inches(0.16))
    base_bar.fill.solid()
    base_bar.fill.fore_color.rgb = COLORS["blue"]
    base_bar.line.fill.background()

    trained_bg = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left + Inches(5.55), top + Inches(0.03), Inches(3.0), Inches(0.16))
    trained_bg.fill.solid()
    trained_bg.fill.fore_color.rgb = RGBColor(226, 232, 240)
    trained_bg.line.fill.background()
    trained_bar = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left + Inches(5.55), top + Inches(0.03), trained_bar_width, Inches(0.16))
    trained_bar.fill.solid()
    trained_bar.fill.fore_color.rgb = COLORS["teal"]
    trained_bar.line.fill.background()

    add_text_block(slide, f"{base_value:.4f}", left + Inches(2.2), top + Inches(0.18), Inches(0.8), Inches(0.2), size=10, color=COLORS["muted"])
    add_text_block(slide, f"{trained_value:.4f}", left + Inches(5.55), top + Inches(0.18), Inches(0.8), Inches(0.2), size=10, color=COLORS["muted"])


OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

prs = Presentation()
slide_width = prs.slide_width
slide_height = prs.slide_height


# Slide 1
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])

hero = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(0.45), Inches(12.4), Inches(6.15))
hero.fill.solid()
hero.fill.fore_color.rgb = COLORS["white"]
hero.line.color.rgb = COLORS["line"]

left_panel = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.45), Inches(0.45), Inches(3.55), Inches(6.15))
left_panel.fill.solid()
left_panel.fill.fore_color.rgb = COLORS["navy"]
left_panel.line.fill.background()

tag = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(0.85), Inches(1.6), Inches(0.42))
tag.fill.solid()
tag.fill.fore_color.rgb = COLORS["teal"]
tag.line.fill.background()
add_text_block(slide, "Soutenance 5 min", Inches(0.9), Inches(0.96), Inches(1.5), Inches(0.2), size=11, color=COLORS["white"], bold=True, align=PP_ALIGN.CENTER)

add_text_block(slide, "AISCA", Inches(0.85), Inches(1.55), Inches(2.5), Inches(0.55), size=28, color=COLORS["white"], bold=True)
add_text_block(slide, "Analyse semantique pour la cartographie des competences et la recommandation de metiers", Inches(0.85), Inches(2.25), Inches(2.6), Inches(1.4), size=17, color=RGBColor(226, 232, 240), bold=False)
add_text_block(slide, "Prototype IA", Inches(0.85), Inches(5.55), Inches(1.2), Inches(0.2), size=11, color=COLORS["teal"], bold=True)
add_text_block(slide, "Streamlit + FastAPI + SBERT + GenAI controlee", Inches(0.85), Inches(5.82), Inches(2.5), Inches(0.45), size=11, color=RGBColor(226, 232, 240))

add_text_block(slide, "Probleme adresse", Inches(4.35), Inches(0.95), Inches(3.0), Inches(0.25), size=16, color=COLORS["navy"], bold=True)
add_text_block(slide, "Relier des reponses utilisateur en langage naturel a un referentiel de competences puis proposer des metiers cibles et un plan de progression explicable.", Inches(4.35), Inches(1.35), Inches(7.6), Inches(0.9), size=18, color=COLORS["text"])

add_stat_card(slide, Inches(4.4), Inches(2.5), Inches(1.75), Inches(1.0), "4", "blocs de competences", COLORS["blue"])
add_stat_card(slide, Inches(6.35), Inches(2.5), Inches(1.75), Inches(1.0), "13", "competences detaillees", COLORS["teal"])
add_stat_card(slide, Inches(8.3), Inches(2.5), Inches(1.75), Inches(1.0), "5", "metiers recommandes", COLORS["gold"])

add_card(
    slide,
    Inches(4.35),
    Inches(4.0),
    Inches(3.55),
    Inches(1.55),
    "Valeur",
    "Passer d'un questionnaire libre a une restitution interpretable: score global, detail par bloc, forces, lacunes et Top metiers.",
    COLORS["blue"],
)
add_card(
    slide,
    Inches(8.05),
    Inches(4.0),
    Inches(3.9),
    Inches(1.55),
    "Positionnement",
    "Prototype pedagogique oriente data/IA, avec une vraie demarche experimentale sur le modele semantique.",
    COLORS["teal"],
)

add_footer(slide, "AISCA | Presentation courte basee sur le rapport technique")


# Slide 2
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])
add_top_band(slide, COLORS["blue"])
add_title(slide, "1. Besoin et objectifs", "Pourquoi AISCA et ce que le projet doit demontrer.")

add_card(
    slide,
    Inches(0.75),
    Inches(1.8),
    Inches(4.0),
    Inches(3.9),
    "Constat de depart",
    "Les parcours data et IA sont hybrides. Les competences sont souvent decrites en texte libre, ce qui rend difficile une orientation fiable avec de simples mots-cles.",
    COLORS["blue"],
)
add_card(
    slide,
    Inches(4.95),
    Inches(1.8),
    Inches(3.4),
    Inches(3.9),
    "Objectifs",
    "1. Analyser un profil semantiquement.\n2. Calculer un score explicable.\n3. Recommander les metiers les plus proches.\n4. Generer un plan d'apprentissage utile.",
    COLORS["teal"],
)
add_card(
    slide,
    Inches(8.55),
    Inches(1.8),
    Inches(3.65),
    Inches(3.9),
    "Promesse du prototype",
    "Montrer une chaine complete: collecte, moteur de score, API, interface web, generation controlee et evaluation du modele.",
    COLORS["gold"],
)

add_text_block(slide, "Question directrice: comment transformer des informations heterogenes en recommandations lisibles, coherentes et peu couteuses ?", Inches(0.85), Inches(6.15), Inches(11.3), Inches(0.45), size=15, color=COLORS["navy"], bold=True)
add_footer(slide, "Enjeu central: passer d'une description libre a une aide a l'orientation interpretable")


# Slide 3
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])
add_top_band(slide, COLORS["teal"])
add_title(slide, "2. Fonctionnement du pipeline", "Le coeur du projet est une chaine semantique simple mais complete.")

pipeline_items = [
    "Questionnaire hybride: texte libre, outils, projets, auto-evaluation",
    "Normalisation des reponses dans un profil textuel unique",
    "Embeddings avec SentenceTransformer",
    "Similarite cosinus avec chaque competence du referentiel",
    "Aggregation en score par bloc puis score global",
    "Top metiers + plan d'apprentissage + bio courte",
]

start_x = Inches(0.78)
step_w = Inches(1.9)
gap = Inches(0.17)
for idx, item in enumerate(pipeline_items, start=1):
    add_pipeline_step(slide, start_x + (idx - 1) * (step_w + gap), Inches(2.0), step_w, Inches(1.15), idx, item, COLORS["teal"] if idx % 2 == 0 else COLORS["blue"])

formula_box = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.1), Inches(5.15), Inches(1.75))
formula_box.fill.solid()
formula_box.fill.fore_color.rgb = COLORS["white"]
formula_box.line.color.rgb = COLORS["line"]
add_text_block(slide, "Logique de score", Inches(1.25), Inches(4.32), Inches(1.8), Inches(0.25), size=15, color=COLORS["navy"], bold=True)
add_text_block(slide, "Pour chaque competence, le moteur retient la meilleure similarite entre les phrases utilisateur et le texte de reference. Les scores sont ensuite moyennes par bloc et ponderes globalement.", Inches(1.25), Inches(4.7), Inches(4.6), Inches(0.9), size=13, color=COLORS["text"])

interp_box = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(6.45), Inches(4.1), Inches(5.25), Inches(1.75))
interp_box.fill.solid()
interp_box.fill.fore_color.rgb = COLORS["white"]
interp_box.line.color.rgb = COLORS["line"]
add_text_block(slide, "Restitution", Inches(6.7), Inches(4.32), Inches(2.0), Inches(0.25), size=15, color=COLORS["navy"], bold=True)
add_text_block(slide, "Le systeme affiche un score global, le detail par bloc, les strengths au-dessus de 0.55, les gaps sous 0.45 et les trois metiers les plus proches.", Inches(6.7), Inches(4.7), Inches(4.7), Inches(0.9), size=13, color=COLORS["text"])
add_footer(slide, "Choix cle: une IA utile mais controlee, avec un comportement robuste meme sans API externe")


# Slide 4
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])
add_top_band(slide, COLORS["gold"])
add_title(slide, "3. Architecture technique", "Une separation simple entre interface, logique metier, moteur et services.")

add_card(
    slide,
    Inches(0.75),
    Inches(1.8),
    Inches(3.0),
    Inches(3.95),
    "Frontend",
    "Streamlit pour la saisie, la visualisation des scores et l'exploration des resultats utilisateur.",
    COLORS["blue"],
)
add_card(
    slide,
    Inches(3.95),
    Inches(1.8),
    Inches(3.0),
    Inches(3.95),
    "Backend API",
    "FastAPI expose les routes /health, /blocks, /job-profiles, /analyze, /semantic-similarity et /enrich.",
    COLORS["teal"],
)
add_card(
    slide,
    Inches(7.15),
    Inches(1.8),
    Inches(2.4),
    Inches(3.95),
    "Moteur",
    "SBERT, similarite cosinus, aggregation par bloc et recommandation Top-3.",
    COLORS["gold"],
)
add_card(
    slide,
    Inches(9.75),
    Inches(1.8),
    Inches(2.45),
    Inches(3.95),
    "Persistance",
    "JSON / JSONL pour les reponses utilisateur, le cache GenAI et le rapport d'evaluation.",
    COLORS["blue"],
)

add_text_block(slide, "Technologies clefs", Inches(0.85), Inches(6.05), Inches(2.0), Inches(0.25), size=14, color=COLORS["navy"], bold=True)
add_text_block(slide, "SentenceTransformers | NumPy | Streamlit | FastAPI | Google Gemini optionnel", Inches(2.6), Inches(6.03), Inches(7.5), Inches(0.3), size=13, color=COLORS["text"])
add_footer(slide, "Le projet peut tourner en mode application web et en mode API")


# Slide 5
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])
add_top_band(slide, COLORS["teal"])
add_title(slide, "4. Resultats et evaluation", "Le prototype fonctionne, mais l'evaluation du modele reste volontairement critique.")

add_text_block(slide, "Referentiel embarque", Inches(0.85), Inches(1.8), Inches(2.0), Inches(0.25), size=15, color=COLORS["navy"], bold=True)
add_bullets(
    slide,
    [
        "4 blocs: Data Analysis, Machine Learning, NLP, Data & MLOps",
        "13 competences detaillees",
        "5 metiers cibles: Data Analyst, ML Engineer, Data Scientist, NLP Engineer, AI Product Lead",
    ],
    Inches(0.9),
    Inches(2.15),
    Inches(5.0),
    Inches(1.7),
    level0_size=16,
    bullet_size=16,
)

legend = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(6.2), Inches(1.82), Inches(5.4), Inches(0.58))
legend.fill.solid()
legend.fill.fore_color.rgb = COLORS["white"]
legend.line.color.rgb = COLORS["line"]
add_text_block(slide, "Comparaison modele de base vs modele entraine AISCA", Inches(6.45), Inches(1.98), Inches(3.4), Inches(0.2), size=13, color=COLORS["navy"], bold=True)
add_text_block(slide, "Base", Inches(9.55), Inches(1.98), Inches(0.45), Inches(0.2), size=10, color=COLORS["blue"], bold=True)
add_text_block(slide, "Fine-tune", Inches(10.25), Inches(1.98), Inches(0.7), Inches(0.2), size=10, color=COLORS["teal"], bold=True)

add_metric_row(slide, Inches(6.25), Inches(2.65), "Moyenne positive", 0.4822, 0.5547)
add_metric_row(slide, Inches(6.25), Inches(3.35), "Moyenne negative", 0.1213, 0.2309)
add_metric_row(slide, Inches(6.25), Inches(4.05), "Marge de separation", 0.3609, 0.3239)

add_card(
    slide,
    Inches(0.85),
    Inches(4.6),
    Inches(4.95),
    Inches(1.45),
    "Lecture du resultat",
    "Le fine-tuning rapproche mieux les paires positives, mais augmente aussi la similarite des negatives. Avec le critere retenu, le modele de base reste gagnant.",
    COLORS["gold"],
)
add_card(
    slide,
    Inches(6.25),
    Inches(4.75),
    Inches(5.35),
    Inches(1.3),
    "Message fort pour la soutenance",
    "Le projet ne survend pas son IA: il mesure, compare et tire une conclusion nuancee.",
    COLORS["teal"],
)
add_footer(slide, "Evaluation observee dans data/model_evaluation_report.json")


# Slide 6
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_background(slide, COLORS["bg"])
add_top_band(slide, COLORS["blue"])
add_title(slide, "5. Limites, perspectives et conclusion", "Ce que le projet prouve aujourd'hui et ce qu'il reste a renforcer.")

add_card(
    slide,
    Inches(0.8),
    Inches(1.85),
    Inches(3.7),
    Inches(3.6),
    "Limites actuelles",
    "Referentiel encore petit, evaluation legere, traces JSON non industrielles, gouvernance et RGPD traites a un niveau minimal, GenAI dependante d'une cle externe.",
    COLORS["red"],
)
add_card(
    slide,
    Inches(4.8),
    Inches(1.85),
    Inches(3.7),
    Inches(3.6),
    "Ameliorations",
    "Elargir le referentiel, creer un vrai jeu annote, ajouter des mesures de ranking, renforcer l'explicabilite et migrer vers une persistance plus robuste.",
    COLORS["gold"],
)
add_card(
    slide,
    Inches(8.8),
    Inches(1.85),
    Inches(3.35),
    Inches(3.6),
    "Conclusion",
    "AISCA est une preuve de concept solide: il combine collecte, analyse semantique, API, interface web et restitution interpretable dans un cas d'usage concret data/IA.",
    COLORS["green"],
)

quote = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(5.8), Inches(10.7), Inches(0.82))
quote.fill.solid()
quote.fill.fore_color.rgb = COLORS["navy"]
quote.line.fill.background()
add_text_block(slide, "A retenir: la force du projet n'est pas seulement le score, mais la chaine complete et explicable de bout en bout.", Inches(1.45), Inches(6.02), Inches(10.1), Inches(0.28), size=16, color=COLORS["white"], bold=True, align=PP_ALIGN.CENTER)
add_footer(slide, "Fin | Questions possibles: pourquoi SBERT ? pourquoi le modele de base gagne ? quelles suites en production ?")


prs.save(OUTPUT_PPTX)


notes = """# AISCA - notes orales 5 minutes

## Slide 1 - Intro (40 sec)
- AISCA est un prototype qui analyse un profil en langage naturel pour le rapprocher d'un referentiel de competences.
- L'idee est d'aller plus loin qu'un simple formulaire a mots-cles.
- Le projet couvre toute la chaine: saisie, moteur semantique, recommandation de metiers et restitution finale.

## Slide 2 - Besoin et objectifs (50 sec)
- Dans les metiers data et IA, les profils sont hybrides et difficiles a evaluer avec des regles fixes.
- L'objectif etait donc de construire une application capable d'analyser semantiquement un profil, de produire un score explicable et de proposer des metiers cibles coherents.
- J'ai aussi ajoute une couche generative pour produire un plan d'apprentissage et une bio courte.

## Slide 3 - Pipeline (1 min 10)
- L'utilisateur remplit un questionnaire riche.
- Les reponses sont converties en phrases normalisees.
- Le moteur genere des embeddings avec SentenceTransformer, puis compare chaque phrase au referentiel via la similarite cosinus.
- On obtient un score par competence, puis par bloc, puis un score global.
- Enfin, le systeme retourne les metiers les plus proches et une restitution interpretable.

## Slide 4 - Architecture (50 sec)
- Streamlit sert a l'interface utilisateur.
- FastAPI expose les fonctionnalites sous forme de services REST.
- Le coeur de la logique est dans le moteur semantique, complete par une couche GenAI optionnelle et un systeme de cache.
- Le stockage reste volontairement simple en JSON, car il s'agit d'un prototype pedagogique.

## Slide 5 - Resultats (1 min)
- Le referentiel actuel contient 4 blocs, 13 competences et 5 metiers cibles.
- J'ai aussi compare le modele de base all-MiniLM-L6-v2 avec un modele fine-tune sur le domaine AISCA.
- Le fine-tuning ameliore les paires positives, mais degrade la marge de separation globale.
- La conclusion importante est que le projet garde une posture experimentale honnete: ici, le modele de base reste le meilleur selon le critere retenu.

## Slide 6 - Limites et conclusion (40 sec)
- Les limites principales sont la taille du referentiel, la legerete de l'evaluation et une gouvernance encore minimale.
- Les suites logiques seraient d'enrichir les donnees, mieux evaluer le modele et renforcer la partie securite et explicabilite.
- En conclusion, AISCA montre qu'on peut construire une preuve de concept complete, utile et interpretable pour l'orientation vers les metiers data et IA.
"""

OUTPUT_NOTES.write_text(notes, encoding="utf-8")
