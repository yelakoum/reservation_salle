"""Point d'entrée de l'API de réservation de salles."""

from fastapi import FastAPI

from reservation_salle.routes import auth, reservations, salles

app = FastAPI(title="Réservation de salles")
app.include_router(auth.router)
app.include_router(salles.router)
app.include_router(reservations.router)


@app.get("/health")
def health():
    """Sonde de santé : renvoie ``{"status": "ok"}``."""
    return {"status": "ok"}
