"""Tests de l'API des tâches, organisés par route."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

TACHE_VALIDE = {"titre": "Ma tâche", "description": "Une description", "dateFin": "2026-12-31"}


# ---------- POST /taches/ ----------


def test_creer_tache_renvoie_201_et_les_valeurs_par_defaut(client: TestClient):
    reponse = client.post("/taches/", json=TACHE_VALIDE)

    assert reponse.status_code == 201
    donnees = reponse.json()
    assert donnees["id"] > 0
    assert donnees["titre"] == "Ma tâche"
    assert donnees["etat"] == "aFaire"  # état par défaut
    assert donnees["dateCreation"] == date.today().isoformat()
    assert donnees["dateMaj"] == date.today().isoformat()


def test_creer_tache_ignore_les_dates_envoyees_par_le_client(client: TestClient):
    reponse = client.post("/taches/", json={**TACHE_VALIDE, "dateCreation": "2000-01-01"})

    assert reponse.json()["dateCreation"] == date.today().isoformat()


def test_creer_tache_supprime_les_espaces_autour_du_titre(client: TestClient):
    reponse = client.post("/taches/", json={**TACHE_VALIDE, "titre": "  Ma tâche  "})

    assert reponse.json()["titre"] == "Ma tâche"


def test_creer_tache_avec_titre_deja_utilise_renvoie_409(client: TestClient):
    client.post("/taches/", json=TACHE_VALIDE)

    reponse = client.post("/taches/", json=TACHE_VALIDE)

    assert reponse.status_code == 409
    assert "déjà utilisé" in reponse.json()["detail"]


@pytest.mark.parametrize(
    "champs_invalides",
    [
        {"titre": ""},
        {"titre": "   "},
        {"titre": "x" * 101},
        {"description": ""},
        {"etat": "inconnu"},
        {"dateFin": "pas-une-date"},
    ],
    ids=["titre_vide", "titre_espaces", "titre_trop_long", "description_vide", "etat_inconnu", "date_invalide"],
)
def test_creer_tache_avec_donnees_invalides_renvoie_422(client: TestClient, champs_invalides: dict):
    reponse = client.post("/taches/", json={**TACHE_VALIDE, **champs_invalides})

    assert reponse.status_code == 422


def test_creer_tache_sans_date_de_fin_renvoie_422(client: TestClient):
    sans_date = {"titre": "Ma tâche", "description": "Une description"}

    assert client.post("/taches/", json=sans_date).status_code == 422


# ---------- GET /taches/ ----------


def test_lister_taches_vide(client: TestClient):
    reponse = client.get("/taches/")

    assert reponse.status_code == 200
    assert reponse.json() == []


def test_lister_taches_pagination(client: TestClient):
    for numero in range(5):
        client.post("/taches/", json={**TACHE_VALIDE, "titre": f"Tâche {numero}"})

    reponse = client.get("/taches/", params={"decalage": 1, "limite": 2})

    assert [t["titre"] for t in reponse.json()] == ["Tâche 1", "Tâche 2"]


def test_lister_taches_refuse_une_limite_trop_grande(client: TestClient):
    assert client.get("/taches/", params={"limite": 101}).status_code == 422


# ---------- GET /taches/{id} ----------


def test_obtenir_tache(client: TestClient, tache: dict):
    reponse = client.get(f"/taches/{tache['id']}")

    assert reponse.status_code == 200
    assert reponse.json() == tache


def test_obtenir_tache_inexistante_renvoie_404(client: TestClient):
    reponse = client.get("/taches/999")

    assert reponse.status_code == 404
    assert reponse.json()["detail"] == "Tâche 999 introuvable"


# ---------- PATCH /taches/{id} ----------


def test_modifier_tache_ne_change_que_les_champs_envoyes(client: TestClient, tache: dict):
    reponse = client.patch(f"/taches/{tache['id']}", json={"etat": "enCours"})

    assert reponse.status_code == 200
    modifiee = reponse.json()
    assert modifiee["etat"] == "enCours"
    assert modifiee["titre"] == tache["titre"]  # inchangé
    assert modifiee["dateFin"] == tache["dateFin"]  # inchangé


def test_modifier_tache_avec_titre_deja_pris_renvoie_409(client: TestClient, tache: dict):
    client.post("/taches/", json={**TACHE_VALIDE, "titre": "Autre tâche"})

    reponse = client.patch(f"/taches/{tache['id']}", json={"titre": "Autre tâche"})

    assert reponse.status_code == 409


def test_modifier_tache_inexistante_renvoie_404(client: TestClient):
    assert client.patch("/taches/999", json={"etat": "terminee"}).status_code == 404


# ---------- DELETE /taches/{id} ----------


def test_supprimer_tache_renvoie_204_puis_la_tache_est_introuvable(client: TestClient, tache: dict):
    reponse = client.delete(f"/taches/{tache['id']}")

    assert reponse.status_code == 204
    assert client.get(f"/taches/{tache['id']}").status_code == 404


def test_supprimer_tache_inexistante_renvoie_404(client: TestClient):
    assert client.delete("/taches/999").status_code == 404
