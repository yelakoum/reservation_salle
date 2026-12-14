from tests.conftest import creer_utilisateur_et_token


def _creer_salle(client):
    token = creer_utilisateur_et_token(client, "manager@example.com", role="office_manager")
    resp = client.post(
        "/salles",
        json={"nom": "Salle A", "capacite": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp.json()["id"]


def test_collaborateur_peut_reserver_et_annuler_sa_reservation(client):
    salle_id = _creer_salle(client)
    token = creer_utilisateur_et_token(client, "collab@example.com", role="collaborateur")
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post(
        f"/salles/{salle_id}/reservations",
        json={"date_debut": "2026-01-01T10:00:00", "date_fin": "2026-01-01T11:00:00"},
        headers=headers,
    )
    assert resp.status_code == 201
    reservation_id = resp.json()["id"]

    resp = client.delete(f"/reservations/{reservation_id}", headers=headers)
    assert resp.status_code == 204


def test_collaborateur_ne_peut_pas_annuler_la_reservation_dautrui(client):
    salle_id = _creer_salle(client)
    token_a = creer_utilisateur_et_token(client, "collabA@example.com", role="collaborateur")
    token_b = creer_utilisateur_et_token(client, "collabB@example.com", role="collaborateur")

    resp = client.post(
        f"/salles/{salle_id}/reservations",
        json={"date_debut": "2026-01-01T10:00:00", "date_fin": "2026-01-01T11:00:00"},
        headers={"Authorization": f"Bearer {token_a}"},
    )
    reservation_id = resp.json()["id"]

    resp = client.delete(
        f"/reservations/{reservation_id}", headers={"Authorization": f"Bearer {token_b}"}
    )
    assert resp.status_code == 403


def test_office_manager_peut_annuler_nimporte_quelle_reservation(client):
    salle_id = _creer_salle(client)
    collab_token = creer_utilisateur_et_token(client, "collabC@example.com", role="collaborateur")
    manager_token = creer_utilisateur_et_token(
        client, "manager2@example.com", role="office_manager"
    )

    resp = client.post(
        f"/salles/{salle_id}/reservations",
        json={"date_debut": "2026-01-01T10:00:00", "date_fin": "2026-01-01T11:00:00"},
        headers={"Authorization": f"Bearer {collab_token}"},
    )
    reservation_id = resp.json()["id"]

    resp = client.delete(
        f"/reservations/{reservation_id}", headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert resp.status_code == 204
