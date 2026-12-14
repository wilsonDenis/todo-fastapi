"""Point d'entrée de l'API. Lancer avec : python -m uvicorn main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from core.exceptions import TitreDejaUtiliseError
from routers import tache

app = FastAPI(
    title="API de gestion des tâches",
    description="""Cette API permet de :
- lister les tâches
- récupérer le détail d'une tâche
- ajouter une tâche
- modifier une tâche
- supprimer une tâche""",
)

app.include_router(tache.router)


@app.exception_handler(TitreDejaUtiliseError)
def titre_deja_utilise(_: Request, erreur: TitreDejaUtiliseError) -> JSONResponse:
    """Traduit l'erreur métier en réponse HTTP 409 Conflict, pour toutes les routes."""
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(erreur)})
