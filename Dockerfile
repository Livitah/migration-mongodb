# Image officielle Python
FROM python:3.13-slim

# Répertoire de travail
WORKDIR /app

# Copier les fichiers nécessaires
COPY requirements.txt .
COPY scripts/ ./scripts
COPY data/ ./data

# Installer les dépendances Python
RUN pip install --upgrade pip setuptools wheel \
    && pip install -r requirements.txt

# Commande par défaut
CMD ["python", "scripts/migrate_csv_to_mongo.py", "--csv", "data/healthcare_dataset.csv", "--db", "medical", "--collection", "patients"]