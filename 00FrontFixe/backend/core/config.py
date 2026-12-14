"""Configuration de l'application, lue depuis les variables d'environnement."""

import os

# En production, définir la variable d'environnement DATABASE_URL.
# La valeur par défaut ne sert qu'au développement local.
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql://apitacheuser:motDePasse@localhost:5432/apitache",
)
