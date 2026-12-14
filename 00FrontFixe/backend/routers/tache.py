"""Routes HTTP des tâches : reçoit les requêtes et délègue le travail au crud."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from crud import tache as crud
from db.database import get_db
from models.tache import Tache
from schemas.tache import TacheCreation, TacheLecture, TacheMiseAJour

LIMITE_MAX = 100

router = APIRouter(prefix="/taches", tags=["Tâches"])

SessionDep = Annotated[Session, Depends(get_db)]


def tache_existante(tache_id: int, db: SessionDep) -> Tache:
    """Dépendance : fournit la tâche demandée, ou répond 404 si elle n'existe pas."""
    tache = crud.obtenir_tache(db, tache_id)
    if tache is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Tâche {tache_id} introuvable")
    return tache


TacheDep = Annotated[Tache, Depends(tache_existante)]


@router.get("/", response_model=list[TacheLecture], summary="Lister les tâches")
def lister_taches(
    db: SessionDep,
    decalage: Annotated[int, Query(ge=0, description="Nombre de tâches à sauter")] = 0,
    limite: Annotated[int, Query(ge=1, le=LIMITE_MAX, description="Nombre maximum de tâches")] = LIMITE_MAX,
):
    return crud.lister_taches(db, decalage=decalage, limite=limite)


@router.get("/{tache_id}", response_model=TacheLecture, summary="Récupérer une tâche")
def obtenir_tache(tache: TacheDep):
    return tache


@router.post(
    "/",
    response_model=TacheLecture,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une tâche",
)
def creer_tache(donnees: TacheCreation, db: SessionDep):
    return crud.creer_tache(db, donnees)


@router.patch("/{tache_id}", response_model=TacheLecture, summary="Modifier une tâche")
def modifier_tache(tache: TacheDep, donnees: TacheMiseAJour, db: SessionDep):
    return crud.modifier_tache(db, tache, donnees)


@router.delete("/{tache_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer une tâche")
def supprimer_tache(tache: TacheDep, db: SessionDep) -> None:
    crud.supprimer_tache(db, tache)
