# 📦 Dossier Models

Ce dossier contient les **modèles machine learning locaux** utilisés par AISCA v2.0.

## 📍 Contenu

### Modèles automatiquement gérés
- **`all-MiniLM-L6-v2/`** - Modèle SBERT pour embeddings sémantiques
  - Taille: ~50 MB
  - Chargé automatiquement au démarrage
  - Utilisé pour calcul de similarité

## 🚀 Comment les modèles sont gérés

### Option 1 : Automatic Download (RECOMMANDÉ)
Les modèles se téléchargent **automatiquement** au premier démarrage:

```bash
python run_both.py
```

Ou:
```bash
streamlit run app/main.py
```

Le système détecte les modèles manquants et les télécharge.

### Option 2 : Manual Download (pour offline/prod)
Si vous voulez pré-télécharger les modèles:

```bash
python scripts/download_models.py
```

Cela télécharge et sauvegarde les modèles dans ce dossier.

## 📋 Structure des modèles

```
models/
├── all-MiniLM-L6-v2/          ← Modèle SBERT
│   ├── 1_Pooling/
│   ├── config.json
│   ├── config_sentence_transformers.json
│   ├── model_config.json
│   ├── modules.json
│   ├── pytorch_model.bin       ← Poids du modèle (~40MB)
│   ├── sentence_bert_config.json
│   ├── special_tokens_map.json
│   ├── tokenizer.json
│   ├── tokenizer_config.json
│   └── vocab.txt
```

## 🔧 Configuration

### Charger depuis un dossier custom

```python
from app.engine import SemanticEngine

engine = SemanticEngine(
    model_name="all-MiniLM-L6-v2"  # Cherche dans models/
)

# Ou chemin complet
from pathlib import Path
custom_path = Path("/chemin/vers/modele")
```

### Variables d'environnement

```bash
# Pas de variable spécifique (auto-detection)
# Le système cherche automatiquement dans models/
```

## 📊 Spécifications des modèles

### all-MiniLM-L6-v2
- **Type**: Sentence-BERT (SBERT)
- **Dimensions**: 384
- **Taille**: ~50 MB (décompressé: ~100 MB en mémoire)
- **Langue**: Multilingue
- **Source**: [HuggingFace](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- **Use case**: Similarité sémantique, clustering, recherche

## 🎯 Usage dans le code

### Dans `app/engine.py`
```python
# Charge automatiquement depuis models/all-MiniLM-L6-v2/
engine = SemanticEngine()

# Ou spécifier un autre modèle
engine = SemanticEngine(model_name="another-model")
```

### Dans les endpoints API (`api.py`)
```python
# Utilise le modèle via SemanticEngine
similarity = engine.model.similarity(emb1, emb2)
```

## 💾 Optimisation

### Cache des embeddings
Le projet utilise aussi un cache JSON automatique:
```python
from app.genai import GenAIClient

client = GenAIClient()  # Auto-cache les résultats GenAI
```

### Pourquoi modèles locaux?
✅ **Performance**: Aucun appel réseau pour SBERT  
✅ **Disponibilité**: Fonctionne offline après premier téléchargement  
✅ **Déploiement**: Facile en Docker/Kubernetes  
✅ **Coût**: Pas de frais API pour les embeddings  
✅ **Vitesse**: Démarrage rapide après cache

## 🔄 Mise à Jour des Modèles

### Télécharger une nouvelle version
```bash
# Supprimer l'ancien
rm -r models/all-MiniLM-L6-v2/

# Retélécharger
python scripts/download_models.py
```

### Ou manuellement
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
model.save("models/all-MiniLM-L6-v2/")
```

## 🐳 Dans Docker

Les modèles sont **inclus dans l'image Docker**:

```dockerfile
# Dockerfile reconstruit le dossier models/
RUN python scripts/download_models.py
```

Ou avec volume:
```bash
docker run -v ./models:/app/models aisca:2.0
```

## 📚 Ressources

- **Documentation SBERT**: https://www.sbert.net/
- **HuggingFace**: https://huggingface.co/sentence-transformers
- **API Doc**: Voir `../docs/project/API_GUIDE.md`

## ✅ Checklist

- [ ] Dossier `models/` créé
- [ ] Modèle `all-MiniLM-L6-v2/` téléchargé
- [ ] Exécuté `python health_check.py` avec succès
- [ ] Démarrage avec `python run_both.py` fonctionne

---

**Les modèles se gèrent automatiquement. Pas d'action requise!** ✨
