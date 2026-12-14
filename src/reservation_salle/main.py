"""Point d'entrée de l'API de réservation de salles."""

import logging
from importlib.metadata import version

from fastapi import FastAPI

from reservation_salle.routes import auth, reservations, salles

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("reservation_salle")

app = FastAPI(
    title="Réservation de salles",
    version=version("reservation-salle"),
    description=(
        "API de réservation de salles de réunion.\n\n"
        "1. Créer un compte avec `POST /collaborateurs`.\n"
        "2. Se connecter avec le bouton **Authorize** (email + mot de passe).\n"
        "3. Utiliser les routes : les collaborateurs réservent et annulent leurs "
        "réservations, l'office manager gère les salles."
    ),
)
app.include_router(auth.router)
app.include_router(salles.router)
app.include_router(reservations.router)


@app.get("/health", tags=["Supervision"], summary="Sonde de santé")
def health():
    """Sonde de santé : renvoie ``{"status": "ok"}``."""
    return {"status": "ok"}
