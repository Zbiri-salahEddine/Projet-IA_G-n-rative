# Étape 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app

# Installer les dépendances système requises
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copier et installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Étape 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Copier les dépendances installées
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copier le code
COPY . .

# Créer un utilisateur non-root pour la sécurité
RUN useradd -m -u 1000 aisca && chown -R aisca:aisca /app
USER aisca

# Variables d'environnement
ENV PYTHONUNBUFFERED=1
ENV ENV=production
EXPOSE 8000 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Par défaut, lancer l'API (recommandé pour prod)
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]

# Pour lancer Streamlit, override avec:
# docker run -p 8501:8501 aisca:2.0 streamlit run app/main.py --server.port 8501
