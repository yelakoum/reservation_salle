"""Schémas Pydantic de validation des entrées et sorties de l'API."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from reservation_salle.models import Role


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
