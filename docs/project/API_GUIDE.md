# API Guide

## Endpoints

- `GET /health`
- `GET /blocks`
- `GET /competencies`
- `GET /competencies/{block_id}`
- `GET /job-profiles`
- `GET /job-profiles/{job_id}`
- `POST /analyze`
- `POST /semantic-similarity`
- `POST /enrich`

## Point important

L'endpoint `POST /analyze` utilise maintenant le meme pipeline que Streamlit :

- normalisation et preparation des phrases
- enrichissement court controle
- embeddings SBERT
- similarite cosinus
- score global pondere
- recommandations Top-3
- plan + bio GenAI avec cache

## Exemple minimal

```json
{
  "name": "Sophie Martin",
  "experience_years": 4,
  "background": "I build data pipelines and machine learning solutions.",
  "flagship_project": "I deployed an NLP similarity service with Python and Docker.",
  "learning_goal": "Become an ML Engineer",
  "technical_skills": {
    "Python programming": 0.9,
    "Modeling": 0.7
  },
  "tools": ["Python", "Docker"],
  "methodologies": ["MLOps", "Agile/Scrum"],
  "target_roles": ["Machine Learning Engineer"]
}
```
