"""Schémas Pydantic : ce que l'API reçoit et renvoie pour une tâche.

En Python, les champs sont en snake_case (date_fin) ; dans le JSON, ils sont
automatiquement convertis en camelCase (dateFin), la convention JavaScript du frontend.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from models.tache import TITRE_LONGUEUR_MAX, EtatTache


class SchemaApi(BaseModel):
    """Configuration commune à tous les schémas de l'API."""

    model_config = ConfigDict(
        alias_generator=to_camel,  # date_fin <-> "dateFin" dans le JSON
        validate_by_name=True,  # accepte aussi date_fin côté Python
        str_strip_whitespace=True,  # "  titre  " -> "titre", et "   " est refusé
    )


class TacheCreation(SchemaApi):
    """Corps de la requête POST. Les dates de création et de mise à jour sont gérées par le serveur."""

    titre: str = Field(min_length=1, max_length=TITRE_LONGUEUR_MAX)
    description: str = Field(min_length=1)
    etat: EtatTache = EtatTache.A_FAIRE
    date_fin: date


class TacheMiseAJour(SchemaApi):
    """Corps de la requête PATCH : seuls les champs envoyés sont modifiés."""

    titre: str | None = Field(default=None, min_length=1, max_length=TITRE_LONGUEUR_MAX)
    description: str | None = Field(default=None, min_length=1)
    etat: EtatTache | None = None
    date_fin: date | None = None


class TacheLecture(SchemaApi):
    """Réponse renvoyée au client."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str
    description: str
    etat: EtatTache
    date_fin: date
    date_creation: date
    date_maj: date
