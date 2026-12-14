"""Point d'entrée de l'API de réservation de salles."""

from fastapi import FastAPI

from reservation_salle.routes import auth

app = FastAPI(title="Réservation de salles")
app.include_router(auth.router)


@app.get("/health")
def health():
    """Sonde de santé : renvoie ``{"status": "ok"}``."""
    return {"status": "ok"}
