# Base ARMv7 pour Raspberry Pi 2B+
FROM arm32v7/python:3.9-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Dépendances système minimales
RUN apt-get update
RUN apt-get install -y --no-install-recommends build-essential gcc g++ curl
# NOTE: Paquets BLAS/LAPACK non installés ici (libatlas-base-dev, libopenblas-dev, liblapack-dev)
# pour compatibilité RPi2. Utiliser une image "full ML" séparée sur une machine plus puissante.
RUN apt-get clean
RUN rm -rf /var/lib/apt/lists/*

# Copier les fichiers de dépendances en premier (cache)
COPY requirements.txt /app/requirements.txt

# Installer les dépendances Python
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code
COPY . /app

# Exposer le port de l'API
EXPOSE 8000

# Variables d'env
ENV DATABASE_URL=sqlite:///data/turfrace.db

# Créer les dossiers nécessaires
RUN mkdir -p /app/data /app/data/raw /app/data/processed /app/data/models

# Initialiser la base au build (facultatif, on relance aussi au start)
RUN python -c "from src.db.init_db import init_db; init_db()"

# Commande par défaut: lancer l'API
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]