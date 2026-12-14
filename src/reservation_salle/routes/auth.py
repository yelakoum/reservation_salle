"""Routes de création de compte et d'authentification."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from reservation_salle.database import get_db
from reservation_salle.models import Collaborateur
from reservation_salle.schemas import CollaborateurCreate, CollaborateurOut, Token
from reservation_salle.security import creer_token, hasher_mot_de_passe, verifier_mot_de_passe

router = APIRouter(tags=["Authentification"])


@router.post("/collaborateurs", response_model=CollaborateurOut, status_code=status.HTTP_201_CREATED)
def creer_collaborateur(donnees: CollaborateurCreate, db: Session = Depends(get_db)):
    """Crée un compte collaborateur (409 si l'email est déjà utilisé)."""
    if db.scalar(select(Collaborateur).where(Collaborateur.email == donnees.email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email déjà utilisé")
    collaborateur = Collaborateur(
        nom=donnees.nom,
        email=donnees.email,
        mot_de_passe_hash=hasher_mot_de_passe(donnees.mot_de_passe),
        role=donnees.role,
    )
    db.add(collaborateur)
    db.commit()
    db.refresh(collaborateur)
    return collaborateur


@router.post("/token", response_model=Token)
def connexion(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Échange email (``username``) + mot de passe contre un jeton d'accès."""
    collaborateur = db.scalar(select(Collaborateur).where(Collaborateur.email == form.username))
    if collaborateur is None or not verifier_mot_de_passe(
        form.password, collaborateur.mot_de_passe_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=creer_token(collaborateur.id))
