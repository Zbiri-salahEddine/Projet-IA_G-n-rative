# AISCA

Prototype de cartographie des competences aligne sur le sujet EFREI RNCP40875 Bloc 2.

## Objectif

Le projet fournit :

- un questionnaire web riche en texte libre et questions guidees
- une analyse semantique basee sur SBERT et similarite cosinus
- un score de couverture pondere par bloc de competences
- un classement Top-3 de profils metier
- une generation controlee de plan d'apprentissage et de bio via GenAI
- des exports JSON/CSV et une trace des appels GenAI

## Pipeline reel

1. Questionnaire utilisateur dans [app/main.py](/c:/Users/sltec/Desktop/AISCA/app/main.py)
2. Preparation des phrases via le pipeline commun dans [app/pipeline.py](/c:/Users/sltec/Desktop/AISCA/app/pipeline.py)
3. Embeddings et similarite cosinus dans [app/engine.py](/c:/Users/sltec/Desktop/AISCA/app/engine.py)
4. Aggregation des scores par bloc et score global
5. Recommandation Top-3 de metiers
6. Generation GenAI limitee et mise en cache dans [app/genai.py](/c:/Users/sltec/Desktop/AISCA/app/genai.py)
7. Persistance des traces dans [data/user_responses.json](/c:/Users/sltec/Desktop/AISCA/data/user_responses.json)

## Structure utile

- [app](/c:/Users/sltec/Desktop/AISCA/app) : frontend Streamlit, moteur semantique, pipeline et GenAI
- [data](/c:/Users/sltec/Desktop/AISCA/data) : referentiels, traces utilisateurs, paires d'evaluation
- [models/api_downloaded](/c:/Users/sltec/Desktop/AISCA/models/api_downloaded) : modeles telecharges
- [scripts](/c:/Users/sltec/Desktop/AISCA/scripts) : scripts de support pour telechargement, entrainement, evaluation et generation des livrables
- [docs](/c:/Users/sltec/Desktop/AISCA/docs) : documents de cadrage et documents projet
- [deliverables](/c:/Users/sltec/Desktop/AISCA/deliverables) : presentations et archive du projet
- [tests](/c:/Users/sltec/Desktop/AISCA/tests) : tests unitaires, integration et debug

## Lancer le projet

```powershell
python -m uvicorn api:app --port 8000
python -m streamlit run app/main.py
```

## Evaluation

Comparer le modele de base et, si present, un modele entraine optionnel :

```powershell
python scripts\evaluate_models.py
```

Le rapport d'evaluation est ecrit dans [data/model_evaluation_report.json](/c:/Users/sltec/Desktop/AISCA/data/model_evaluation_report.json).

Le depot final utilise le modele local de base dans [models/api_downloaded](/c:/Users/sltec/Desktop/AISCA/models/api_downloaded). Aucun modele fine-tune n'est requis pour respecter l'enonce.

## Verifications rapides

```powershell
python -m unittest tests.unit.test_engine -v
python tests\integration\test_api_direct.py
```

## Limites connues

- le referentiel est petit et pedagogique
- l'evaluation du modele reste legere, pas industrielle
- la gouvernance est tracee de facon minimale, pas au niveau d'un produit RGPD en production

## Documents de cadrage

- [VFinale- Projet IA Générative - Analyse Sémantique pour la Cartographie des Compétences et la Recommandation de Métiers.pdf](/c:/Users/sltec/Desktop/AISCA/docs/brief/VFinale-%20Projet%20IA%20G%C3%A9n%C3%A9rative%20-%20Analyse%20S%C3%A9mantique%20pour%20la%20Cartographie%20des%20Comp%C3%A9tences%20et%20la%20Recommandation%20de%20M%C3%A9tiers.pdf)
- [Guide de Rapport Projet IA Générative et Consignes de Soutenance.pdf](/c:/Users/sltec/Desktop/AISCA/docs/brief/Guide%20de%20Rapport%20Projet%20IA%20G%C3%A9n%C3%A9rative%20et%20Consignes%20de%20Soutenance.pdf)
- [Grille de Notation PJ IA Générative en correspondance avec le Bloc 2 RNCP40875 (1).xlsx](/c:/Users/sltec/Desktop/AISCA/docs/brief/Grille%20de%20Notation%20PJ%20IA%20G%C3%A9n%C3%A9rative%20en%20correspondance%20avec%20le%20Bloc%202%20RNCP40875%20%281%29.xlsx)
