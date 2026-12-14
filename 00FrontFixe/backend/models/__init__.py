"""Importer ici chaque modèle pour qu'Alembic le détecte (voir alembic/env.py)."""

from models.tache import EtatTache, Tache

__all__ = ["EtatTache", "Tache"]
