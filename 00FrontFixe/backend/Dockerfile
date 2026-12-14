# Image de base légère avec Python 3.13
FROM python:3.13-slim

# Pas de fichiers .pyc, et les logs s'affichent immédiatement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# psycopg2 se compile : il a besoin d'un compilateur C et des en-têtes de PostgreSQL
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Les dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Puis le code (change souvent, donc copié en dernier)
COPY . .

EXPOSE 8000

# Applique les migrations, puis démarre l'API (0.0.0.0 = accessible depuis l'extérieur du conteneur)
CMD ["sh", "-c", "alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 8000"]
