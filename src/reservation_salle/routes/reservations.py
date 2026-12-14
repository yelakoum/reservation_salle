"""Routes de consultation et d'annulation des réservations."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from reservation_salle.database import get_db
from reservation_salle.models import Collaborateur, Reservation, Role
from reservation_salle.schemas import ReservationOut
from reservation_salle.security import get_current_user

logger = logging.getLogger("reservation_salle")

router = APIRouter(prefix="/reservations", tags=["Réservations"])


@router.get(
    "",
    response_model=list[ReservationOut],
    summary="Lister les réservations",
    description="Liste toutes les réservations, triées par date de début.",
    responses={401: {"description": "Non authentifié"}},
)
def lister_reservations(
    db: Session = Depends(get_db), _: Collaborateur = Depends(get_current_user)
):
    """Liste toutes les réservations (utilisateur authentifié)."""
    return db.scalars(select(Reservation).order_by(Reservation.date_debut)).all()


@router.delete(
    "/{reservation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Annuler une réservation",
    description="Un collaborateur annule uniquement ses propres réservations ; "
    "l'office manager peut annuler n'importe laquelle.",
    responses={
        401: {"description": "Non authentifié"},
        403: {"description": "Réservation d'un autre collaborateur"},
        404: {"description": "Ressource introuvable"},
    },
)
def annuler_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    user: Collaborateur = Depends(get_current_user),
):
    """Annule une réservation.

    Un collaborateur ne peut annuler que ses propres réservations (403 sinon) ;
    un office_manager peut annuler n'importe quelle réservation.
    """
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Réservation introuvable")
    if user.role != Role.office_manager and reservation.collaborateur_id != user.id:
        logger.warning(
            "Annulation refusée reservation_id=%s collaborateur_id=%s", reservation_id, user.id
        )
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission refusée")
    salle_id = reservation.salle_id
    db.delete(reservation)
    db.commit()
    logger.info(
        "Réservation annulée reservation_id=%s salle_id=%s par collaborateur_id=%s role=%s",
        reservation_id,
        salle_id,
        user.id,
        user.role.value,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
