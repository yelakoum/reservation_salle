"""Schémas Pydantic de validation des entrées et sorties de l'API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from reservation_salle.models import Role, StatutSalle


class CollaborateurCreate(BaseModel):
    """Corps de ``POST /collaborateurs``."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nom": "Alice Martin",
                    "email": "alice@example.com",
                    "mot_de_passe": "secret123",
                    "role": "collaborateur",
                }
            ]
        }
    )

    nom: str = Field(min_length=1, max_length=100, description="Nom affiché")
    email: EmailStr = Field(description="Email, sert d'identifiant de connexion")
    mot_de_passe: str = Field(min_length=6, description="Mot de passe (6 caractères minimum)")
    role: Role = Field(default=Role.collaborateur, description="collaborateur ou office_manager")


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

    model_config = ConfigDict(json_schema_extra={"examples": [{"nom": "Salle A", "capacite": 10}]})

    nom: str = Field(min_length=1, max_length=100, description="Nom de la salle")
    capacite: int = Field(gt=0, description="Nombre de places (> 0)")


class SalleUpdate(BaseModel):
    """Corps de ``PATCH /salles/{salle_id}`` : tous les champs sont optionnels."""

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"statut": "bloquee", "capacite": 12}]}
    )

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

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"date_debut": "2026-01-01T10:00:00", "date_fin": "2026-01-01T11:00:00"}]
        }
    )

    date_debut: datetime = Field(description="Début de la réservation (ISO 8601)")
    date_fin: datetime = Field(description="Fin de la réservation, exclue (ISO 8601)")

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
