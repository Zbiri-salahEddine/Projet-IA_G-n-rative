# ☁️ API Models - Configuration Gemini API

⚠️ **IMPORTANT**: Ce dossier ne contient **PAS** de modèles ML locaux, mais la **configuration** pour utiliser les modèles Gemini via l'API Google.

## 📍 Contenu

```
api_models/
├── config.json        ← Configuration Gemini + modèles disponibles
├── README.md          ← Ce fichier
└── [configs custom]   ← Configurations futures
```

**Taille totale**: ~5 KB (configuration seulement, pas de modèles)

## 🔑 Architecture: Cloud API, pas Local ML

### Flux de Données

```
Votre App (FastAPI)
       ↓
app/genai.py (lit config depuis api_models/)
       ↓
Google Gemini API (Cloud)
       ├─ gemini-1.5-flash (Fast)
       ├─ gemini-2.0-flash (Enhanced)
       └─ gemini-pro (Advanced)
       ↓
Réponse texte enrichi
```

### Vs. Modèles Locaux (`models/`)

| Aspect | Local (`models/`) | Cloud (`api_models/`) |
|--------|---|---|
| **Type** | PyTorch, SBERT, ML | Configuration JSON |
| **Emplacement** | Votre disque | Google Cloud |
| **Latence** | ~50-100ms | ~500-2000ms |
| **Coût** | Gratuit | Freemium/Payant |
| **Internet** | Non requis | Obligatoire |
| **Installation** | Fichiers volumineux | Config légère |
| **Maintenance** | Vous-même | Google |

## 🚀 Configuration `config.json`

### Structure
```json
{
  "provider": "gemini",
  "default_model": "gemini-1.5-flash",
  "available_models": [
    {
      "id": "gemini-1.5-flash",
      "name": "Gemini 1.5 Flash",
      "cost_per_million_tokens": 0.075,
      "recommended_use_cases": ["text_enrichment", "fast_analysis"]
    },
    {
      "id": "gemini-2.0-flash",
      "name": "Gemini 2.0 Flash",
      "cost_per_million_tokens": 0.1,
      "recommended_use_cases": ["content_generation", "analysis"]
    },
    {
      "id": "gemini-pro",
      "name": "Gemini Pro",
      "cost_per_million_tokens": 0.5,
      "recommended_use_cases": ["complex_reasoning"]
    }
  ],
  "system_messages": {
    "enrichment": "Enrichir et améliorer le texte fourni...",
    "analysis": "Analyser profondément le contenu fourni...",
    "generation": "Générer du contenu cohérent et utile..."
  }
}
```

## 📝 Utilisation dans le Code

### Dans `app/genai.py`
```python
import json
import google.generativeai as genai
from pathlib import Path
import os

class GenAIClient:
    def __init__(self):
        # Charger config depuis api_models/
        config_path = Path(__file__).parent.parent / "api_models" / "config.json"
        with open(config_path) as f:
            self.config = json.load(f)
        
        # Récupérer clé API
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model_id = self.config.get("default_model", "gemini-1.5-flash")
            self.model = genai.GenerativeModel(self.model_id)
            self.enabled = True
        else:
            self.enabled = False
            self.model = None
    
    def generate(self, prompt: str, model_id: str = None) -> str:
        """Générer du contenu avec Gemini"""
        if not self.enabled:
            return None
        
        model_id = model_id or self.model_id
        model = genai.GenerativeModel(model_id)
        response = model.generate_content(prompt)
        return response.text
```

### Dans `api.py` (Endpoint `/enrich`)
```python
from app.genai import GenAIClient
from fastapi import HTTPException

genai_client = GenAIClient()

@app.post("/enrich")
async def enrich_text(request: EnrichmentRequest):
    """Enrichir un texte avec Gemini"""
    if not genai_client.enabled:
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY non configurée. Voir api_models/README.md"
        )
    
    # Charger system message depuis config
    system_msg = genai_client.config["system_messages"]["enrichment"]
    prompt = f"{system_msg}\n\nTexte: {request.text}"
    
    enriched = genai_client.generate(prompt)
    
    return {
        "original": request.text,
        "enriched": enriched,
        "model_used": genai_client.model_id,
        "service": "Google Gemini API"
    }
```

## 📊 Modèles Disponibles

### 1. Gemini 1.5 Flash ⚡ (Recommandé par défaut)
```json
{
  "id": "gemini-1.5-flash",
  "latency_ms": 500,
  "cost_per_million_tokens": 0.075,
  "context_window": 1000000,
  "best_for": ["text_enrichment", "fast_analysis", "prototyping"]
}
```

### 2. Gemini 2.0 Flash ⚡⚡ (Équilibré)
```json
{
  "id": "gemini-2.0-flash",
  "latency_ms": 800,
  "cost_per_million_tokens": 0.1,
  "context_window": 1000000,
  "best_for": ["content_generation", "recommendations"]
}
```

### 3. Gemini Pro 🧠 (Avancé)
```json
{
  "id": "gemini-pro",
  "latency_ms": 2000,
  "cost_per_million_tokens": 0.5,
  "context_window": 32768,
  "best_for": ["complex_reasoning", "detailed_analysis"]
}
```

## 🔐 Configuration Requise

### Étape 1: Obtenir une clé API
```
1. Aller à https://aistudio.google.com/apikey
2. Cliquer "Create API Key"
3. Copier la clé (format: AIzaSy...)
```

### Étape 2: Configurer l'environnement

**Windows (PowerShell)**:
```powershell
$env:GOOGLE_API_KEY = "AIzaSy..."
```

**Windows (CMD)**:
```cmd
set GOOGLE_API_KEY=AIzaSy...
```

**Linux/Mac**:
```bash
export GOOGLE_API_KEY=AIzaSy...
```

### Étape 3: Installer la libraire
```bash
pip install google-generativeai
```

### Étape 4: Test
```python
import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")
response = model.generate_content("Dis bonjour!")
print(response.text)
```

## 💰 Tarification & Limites

### Tier Gratuit
```
• Requêtes par minute: jusqu'à 15 RPM
• Contexte: jusqu'à 32K tokens
• Coût: GRATUIT ✅
• SLA: Non garanti
```

### Pricing (Payant)
```
gemini-1.5-flash:  $0.075 / million tokens (input)
gemini-2.0-flash:  $0.1 / million tokens (input)
gemini-pro:        $0.5 / million tokens (input)

Exemple:
- 1000 requêtes × 500 tokens = 500K tokens
- Coût (flash): 500K × $0.075 / 1M = $0.0375 ✔️ très bon marché!
```

## ✅ Checklist de Configuration

- [ ] Clé API Google obtenue (https://aistudio.google.com/apikey)
- [ ] `GOOGLE_API_KEY` configurée dans l'environnement
- [ ] `google-generativeai` installé (`pip install google-generativeai`)
- [ ] Test API Gemini fonctionnel (script de test plus haut)
- [ ] `app/genai.py` loadé correctement
- [ ] Endpoint `/enrich` testé et fonctionnel
- [ ] Production prête

## 🔧 Troubleshooting

### Erreur: "GOOGLE_API_KEY not found"
```bash
# Vérifier la variable d'environnement
echo $GOOGLE_API_KEY    # Linux/Mac
echo %GOOGLE_API_KEY%   # Windows CMD
$env:GOOGLE_API_KEY     # Windows PowerShell

# Si vide, configurer à nouveau
export GOOGLE_API_KEY=AIzaSy...
```

### Erreur: "403 Forbidden"
```
1. Clé API expirée → Créer une nouvelle
2. Quota dépassé → Attendre ou passer en payant
3. API non activée → Vérifier dans Google Cloud Console
```

### Erreur: "Module google.generativeai not found"
```bash
pip install --upgrade google-generativeai
pip list | grep google-generativeai  # Vérifier installation
```

## 📚 Ressources

- [Google AI Studio](https://aistudio.google.com/)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Pricing & Models](https://ai.google.dev/pricing)
- [API Reference](https://ai.google.dev/api)

## 🎯 Prochaines Étapes

1. **Configuration API** (PRIORITÉ HAUTE)
   - [ ] Configurer `GOOGLE_API_KEY`
   - [ ] Tester endpoint `/enrich`
   - [ ] Vérifier coûts API

2. **Personnalisation**
   - [ ] Modifier system messages dans `config.json`
   - [ ] Ajouter nouveaux use cases
   - [ ] Configurer rate limiting

3. **Production**
   - [ ] Monitorer les coûts Google Cloud
   - [ ] Implémenter caching des réponses
   - [ ] Ajouter retry logic

---

**Résumé**: `api_models/` = Configuration Cloud ☁️, pas de modèles locaux!
```

## 📊 Taille et Espace

```
api_models/
├── Total: 87.6 MB
├── pytorch_model.bin: 85.8 MB
└── Config + tokenizer: 1.8 MB
```

**Espace total requis**: ~175 MB (models + api_models)

## 🆚 Comparaison LOCAL vs API

### LOCAL (Streamlit)
```
app/ → engine.py → models/all-MiniLM-L6-v2/
              ↓
         Chargement
              ↓
         UI Interactive
```

### API (FastAPI)
```
api.py → Charger depuis api_models/all-MiniLM-L6-v2/
    ↓
Chargement
    ↓
REST Endpoints
```

## 🔄 Synchronisation des Modèles

Si vous mettez à jour un modèle, mettez à jour les deux:

### Mise à jour
```bash
# Étape 1: Télécharger un nouveau modèle
python -c "
from sentence_transformers import SentenceTransformer
m = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
m.save('models/all-mpnet-base-v2/')
m.save('api_models/all-mpnet-base-v2/')
"

# Étape 2: Modifier engine.py et api.py
# Pour utiliser "all-mpnet-base-v2" au lieu d'all-MiniLM-L6-v2
```

## 🚀 Utilisation dans l'API

### Endpoint qui utilise le modèle
```python
# Dans api.py
@app.post("/semantic-similarity")
async def compute_similarity(request: SemanticSimilarityRequest):
    """Utilise le modèle chargé depuis api_models/"""
    
    # Le modèle est chargé une seule fois au startup
    emb1 = engine.model.encode(request.text1)
    emb2 = engine.model.encode(request.text2)
    
    similarity = float(engine.model.similarity(emb1, emb2)[0][0])
    return SemanticSimilarityResponse(
        text1=request.text1,
        text2=request.text2,
        similarity_score=round(similarity, 3),
    )
```

## 💾 Optimisation du Cache

### Cache mémoire (après démarrage)
```
API Memory Usage:
├── Modèle SBERT: ~400 MB
├── FastAPI framework: ~50 MB
├── Embeddings cache: ~20 MB
└── Total: ~470 MB par instance
```

## 📝 Instructions de Maintenance

### Vérifier l'intégrité
```bash
# Vérifier que les fichiers existent
ls -la api_models/all-MiniLM-L6-v2/
# Devrait afficher: 12 fichiers, ~87.6 MB

# Tester le chargement
python -c "
from pathlib import Path
from sentence_transformers import SentenceTransformer
m = SentenceTransformer(str(Path('api_models/all-MiniLM-L6-v2')))
print('✅ Modèle chargé avec succès!')
"
```

### Nettoyer si besoin
```bash
# Supprimer et re-copier
rm -r api_models/all-MiniLM-L6-v2/
xcopy models\all-MiniLM-L6-v2 api_models\all-MiniLM-L6-v2 /E /I /Y
```

## 🔗 Liens Utiles

- [models/README.md](../models/README.md) - Modèles LOCAL
- [API_GUIDE.md](../../docs/project/API_GUIDE.md) - Guide API
- [api.py](../api.py) - Code de l'API

## ✅ Checklist

- [x] Dossier `api_models/` créé
- [x] Modèle SBERT copié dedans
- [x] Documentation créée
- [ ] Configurer `api.py` pour utiliser ce dossier
- [ ] Tester: `python test_api_client.py`

---

**Les modèles API sont prêts!** ✨

Vous pouvez maintenant lancer:
```bash
python run_both.py
```

Ou séparément:
```bash
# API (avec modèles api_models/)
python -m uvicorn api:app --port 8000

# LOCAL (avec modèles models/)
streamlit run app/main.py
```
