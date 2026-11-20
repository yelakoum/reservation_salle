from tests.conftest import creer_utilisateur_et_token


def test_collaborateur_ne_peut_pas_creer_de_salle(client):
    token = creer_utilisateur_et_token(client, "collab@example.com", role="collaborateur")
    resp = client.post(
        "/salles",
        json={"nom": "Salle A", "capacite": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


def test_office_manager_peut_creer_une_salle(client):
    token = creer_utilisateur_et_token(client, "manager@example.com", role="office_manager")
    resp = client.post(
        "/salles",
        json={"nom": "Salle A", "capacite": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    assert resp.json()["nom"] == "Salle A"


def test_lister_salles_accessible_a_tous(client):
    manager_token = creer_utilisateur_et_token(client, "manager2@example.com", role="office_manager")
    client.post(
        "/salles",
        json={"nom": "Salle B", "capacite": 4},
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    collab_token = creer_utilisateur_et_token(client, "collab2@example.com", role="collaborateur")
    resp = client.get("/salles", headers={"Authorization": f"Bearer {collab_token}"})
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_lister_salles_sans_token_est_refuse(client):
    resp = client.get("/salles")
    assert resp.status_code == 401
