"""Fixtures partagées par tous les tests.

Chaque test tourne sur une base SQLite en mémoire, neuve et vide :
la vraie base PostgreSQL n'est jamais touchée, et les tests ne dépendent pas les uns des autres.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from db.database import Base, get_db
from main import app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    # StaticPool : une seule connexion partagée, sinon chaque connexion verrait une base en mémoire différente
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    SessionTest = sessionmaker(bind=engine, autoflush=False)

    def get_db_test() -> Generator[Session, None, None]:
        db = SessionTest()
        try:
            yield db
        finally:
            db.close()

    # Remplace la dépendance get_db par celle de test, pour toutes les routes
    app.dependency_overrides[get_db] = get_db_test
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def tache(client: TestClient) -> dict:
    """Une tâche déjà créée, pour les tests de lecture, modification et suppression."""
    reponse = client.post(
        "/taches/",
        json={"titre": "Réviser FastAPI", "description": "Relire le guide", "dateFin": "2026-12-31"},
    )
    assert reponse.status_code == 201
    return reponse.json()
