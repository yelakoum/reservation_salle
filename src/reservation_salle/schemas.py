"""Schémas Pydantic de validation des entrées et sorties de l'API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from reservation_salle.models import Role, StatutSalle


class CollaborateurCreate(BaseModel):
    """Corps de ``POST /collaborateurs``."""

    nom: str = Field(min_length=1, max_length=100)
    email: EmailStr
    mot_de_passe: str = Field(min_length=6)
    role: Role = Role.collaborateur


class CollaborateurOut(BaseModel):
    """Collaborateur renvoyé par l'API (jamais le mot de passe)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    email: EmailStr
    role: Role


class Token(BaseModel):
    """Réponse de ``POST /token``."""

    access_token: str
    token_type: str = "bearer"


# ---------- Salles ----------

class SalleCreate(BaseModel):
    """Corps de ``POST /salles``."""

    nom: str = Field(min_length=1, max_length=100)
    capacite: int = Field(gt=0)


class SalleUpdate(BaseModel):
    """Corps de ``PATCH /salles/{salle_id}`` : tous les champs sont optionnels."""

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    capacite: int | None = Field(default=None, gt=0)
    statut: StatutSalle | None = None


class SalleOut(BaseModel):
    """Salle renvoyée par l'API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    capacite: int
    statut: StatutSalle


# ---------- Réservations ----------

class ReservationCreate(BaseModel):
    """Corps de ``POST /salles/{salle_id}/reservations`` : période [début, fin[."""

    date_debut: datetime
    date_fin: datetime

    @model_validator(mode="after")
    def verifier_periode(self):
        """Refuse une période vide ou inversée (422)."""
        if self.date_fin <= self.date_debut:
            raise ValueError("date_fin doit être postérieure à date_debut")
        return self


class ReservationOut(BaseModel):
    """Réservation renvoyée par l'API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    salle_id: int
    collaborateur_id: int
    date_debut: datetime
    date_fin: datetime
