"""Accès aux données des tâches. Aucune notion HTTP ici : uniquement la base."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.exceptions import TitreDejaUtiliseError
from models.tache import Tache
from schemas.tache import TacheCreation, TacheMiseAJour


def lister_taches(db: Session, *, decalage: int = 0, limite: int = 100) -> list[Tache]:
    requete = select(Tache).order_by(Tache.id).offset(decalage).limit(limite)
    return list(db.scalars(requete))


def obtenir_tache(db: Session, tache_id: int) -> Tache | None:
    return db.get(Tache, tache_id)


def creer_tache(db: Session, donnees: TacheCreation) -> Tache:
    tache = Tache(**donnees.model_dump())
    db.add(tache)
    _valider(db, tache)
    return tache


def modifier_tache(db: Session, tache: Tache, donnees: TacheMiseAJour) -> Tache:
    # exclude_unset : seuls les champs réellement envoyés par le client sont modifiés
    for champ, valeur in donnees.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(tache, champ, valeur)
    _valider(db, tache)
    return tache


def supprimer_tache(db: Session, tache: Tache) -> None:
    db.delete(tache)
    db.commit()


def _valider(db: Session, tache: Tache) -> None:
    """Valide la transaction et recharge la tâche depuis la base.

    La seule contrainte que Pydantic ne peut pas vérifier seul est l'unicité du titre :
    une IntegrityError signifie donc un titre déjà pris.
    """
    try:
        db.commit()
    except IntegrityError as erreur:
        db.rollback()
        raise TitreDejaUtiliseError(tache.titre) from erreur
    db.refresh(tache)
