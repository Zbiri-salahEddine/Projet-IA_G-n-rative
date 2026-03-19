# Alignment Summary

## Aligne avec le sujet

- questionnaire hybride avec texte libre, sliders, selecteurs et listes
- stockage structure en JSON
- embeddings SBERT + similarite cosinus
- score global pondere par bloc
- recommandation Top-3 de metiers
- visualisations Streamlit
- usage limite de GenAI avec cache
- pipeline commun entre Streamlit et FastAPI

## Ajoute pour mieux couvrir la grille

- journal minimal des appels GenAI dans [data/genai_calls.jsonl](/c:/Users/sltec/Desktop/AISCA/data/genai_calls.jsonl)
- evaluation du modele de base et comparaison optionnelle via [evaluate_models.py](/c:/Users/sltec/Desktop/AISCA/scripts/evaluate_models.py)

## Ce qui reste a presenter dans le rapport/soutenance

- methode projet: Agile/Kanban, planning, risques, repartition des taches
- schema d'architecture lisible
- captures d'ecran de l'interface
- discussion critique des limites, notamment gouvernance, biais, RGPD, taille du dataset
