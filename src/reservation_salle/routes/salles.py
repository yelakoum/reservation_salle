"""Routes de gestion des salles et de leurs réservations."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from reservation_salle.database import get_db
from reservation_salle.models import Collaborateur, Reservation, Role, Salle, StatutSalle
from reservation_salle.schemas import (
    ReservationCreate,
    ReservationOut,
    SalleCreate,
    SalleOut,
    SalleUpdate,
)
from reservation_salle.security import get_current_user, require_role

router = APIRouter(prefix="/salles", tags=["Salles"])


def get_salle_ou_404(salle_id: int, db: Session) -> Salle:
    """Retourne la salle demandée ou lève une erreur 404."""
    salle = db.get(Salle, salle_id)
    if salle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Salle introuvable")
    return salle


@router.post("", response_model=SalleOut, status_code=status.HTTP_201_CREATED)
def creer_salle(
    donnees: SalleCreate,
    db: Session = Depends(get_db),
    _: Collaborateur = Depends(require_role(Role.office_manager)),
):
    """Crée une salle (office_manager)."""
    salle = Salle(nom=donnees.nom, capacite=donnees.capacite)
    db.add(salle)
    db.commit()
    db.refresh(salle)
    return salle


@router.get("", response_model=list[SalleOut])
def lister_salles(db: Session = Depends(get_db), _: Collaborateur = Depends(get_current_user)):
    """Liste toutes les salles (utilisateur authentifié)."""
    return db.scalars(select(Salle).order_by(Salle.id)).all()


@router.patch("/{salle_id}", response_model=SalleOut)
def modifier_salle(
    salle_id: int,
    donnees: SalleUpdate,
    db: Session = Depends(get_db),
    _: Collaborateur = Depends(require_role(Role.office_manager)),
):
    """Modifie une salle (office_manager).

    Règle de gestion : la capacité ne peut être modifiée que si la salle est
    bloquée (ou bloquée dans la même requête), sinon 409.
    """
    salle = get_salle_ou_404(salle_id, db)
    champs = donnees.model_dump(exclude_unset=True)
    if "capacite" in champs and champs["capacite"] != salle.capacite:
        statut_final = champs.get("statut", salle.statut)
        if statut_final != StatutSalle.bloquee:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="La salle doit être bloquée pour modifier sa capacité",
            )
    for champ, valeur in champs.items():
        setattr(salle, champ, valeur)
    db.commit()
    db.refresh(salle)
    return salle


@router.delete("/{salle_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_salle(
    salle_id: int,
    db: Session = Depends(get_db),
    _: Collaborateur = Depends(require_role(Role.office_manager)),
):
    """Supprime une salle et ses réservations (office_manager)."""
    salle = get_salle_ou_404(salle_id, db)
    db.delete(salle)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{salle_id}/reservations", response_model=list[ReservationOut])
def lister_reservations_salle(
    salle_id: int, db: Session = Depends(get_db), _: Collaborateur = Depends(get_current_user)
):
    """Liste les réservations d'une salle (utilisateur authentifié)."""
    get_salle_ou_404(salle_id, db)
    return db.scalars(
        select(Reservation).where(Reservation.salle_id == salle_id).order_by(Reservation.date_debut)
    ).all()


@router.post(
    "/{salle_id}/reservations", response_model=ReservationOut, status_code=status.HTTP_201_CREATED
)
def creer_reservation(
    salle_id: int,
    donnees: ReservationCreate,
    db: Session = Depends(get_db),
    user: Collaborateur = Depends(get_current_user),
):
    """Réserve une salle sur la période [date_debut, date_fin[.

    Refus 409 si la salle est bloquée ou si le créneau chevauche une
    réservation existante.
    """
    salle = get_salle_ou_404(salle_id, db)
    if salle.statut == StatutSalle.bloquee:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Salle bloquée")
    chevauchement = db.scalar(
        select(Reservation).where(
            Reservation.salle_id == salle_id,
            Reservation.date_debut < donnees.date_fin,
            Reservation.date_fin > donnees.date_debut,
        )
    )
    if chevauchement is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Créneau déjà réservé")
    reservation = Reservation(
        salle_id=salle_id,
        collaborateur_id=user.id,
        date_debut=donnees.date_debut,
        date_fin=donnees.date_fin,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation
