"""Modèle SQLAlchemy : la table `tache` en base de données."""

from datetime import date
from enum import Enum

from sqlalchemy import Date, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base

TITRE_LONGUEUR_MAX = 100


class EtatTache(str, Enum):
    A_FAIRE = "aFaire"
    EN_COURS = "enCours"
    TERMINEE = "terminee"


class Tache(Base):
    __tablename__ = "tache"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    titre: Mapped[str] = mapped_column(String(TITRE_LONGUEUR_MAX), unique=True)
    description: Mapped[str] = mapped_column(String)
    # Stocké en texte, avec une contrainte CHECK : la base refuse tout état inconnu
    etat: Mapped[EtatTache] = mapped_column(
        SqlEnum(
            EtatTache,
            name="etat_tache",
            native_enum=False,
            create_constraint=True,
            length=20,
            values_callable=lambda enum: [membre.value for membre in enum],
        ),
        default=EtatTache.A_FAIRE,
    )
    date_fin: Mapped[date] = mapped_column(Date)
    # Dates gérées par le serveur, jamais envoyées par le client
    date_creation: Mapped[date] = mapped_column(Date, default=date.today)
    date_maj: Mapped[date] = mapped_column(Date, default=date.today, onupdate=date.today)
