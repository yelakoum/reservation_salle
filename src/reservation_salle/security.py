"""Authentification et contrôle d'accès (RBAC).

Choix d'implémentation :

* **Mot de passe** : jamais stocké en clair. On stocke un hash PBKDF2-HMAC-SHA256
  salé (bibliothèque standard ``hashlib``), au format ``sel$hash`` en hexadécimal.
* **Jeton** : un JWT signé (HS256) avec la clé ``SECRET_KEY`` lue dans les
  variables d'environnement. Il contient l'identifiant du collaborateur (``sub``)
  et une date d'expiration (``exp``).
* **Rôles** : un attribut ``role`` (énumération :class:`~reservation_salle.models.Role`)
  sur le collaborateur. Deux rôles fixes ne justifient pas de tables role/permission.
"""

import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from reservation_salle.database import get_db
from reservation_salle.models import Collaborateur, Role

SECRET_KEY = os.environ.get("SECRET_KEY", "changer-cette-cle-en-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
PBKDF2_ITERATIONS = 200_000

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def hasher_mot_de_passe(mot_de_passe: str) -> str:
    """Retourne le hash salé ``sel$hash`` d'un mot de passe.

    :param mot_de_passe: mot de passe en clair
    :return: chaîne à stocker en base
    """
    sel = secrets.token_bytes(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, PBKDF2_ITERATIONS)
    return f"{sel.hex()}${empreinte.hex()}"


def verifier_mot_de_passe(mot_de_passe: str, mot_de_passe_hash: str) -> bool:
    """Vérifie un mot de passe en clair contre le hash stocké.

    :param mot_de_passe: mot de passe saisi
    :param mot_de_passe_hash: valeur ``sel$hash`` stockée en base
    :return: ``True`` si le mot de passe correspond
    """
    try:
        sel_hex, empreinte_hex = mot_de_passe_hash.split("$")
    except ValueError:
        return False
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode(), bytes.fromhex(sel_hex), PBKDF2_ITERATIONS
    )
    # comparaison en temps constant (évite les attaques par mesure du temps)
    return hmac.compare_digest(empreinte.hex(), empreinte_hex)


def creer_token(collaborateur_id: int) -> str:
    """Crée un JWT signé pour un collaborateur.

    :param collaborateur_id: identifiant du collaborateur authentifié
    :return: le jeton encodé
    """
    expiration = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(collaborateur_id), "exp": expiration}, SECRET_KEY, ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Collaborateur:
    """Dépendance FastAPI : retourne le collaborateur authentifié par le jeton.

    :raises HTTPException: 401 si le jeton est absent, invalide ou expiré
    """
    erreur = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants invalides",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        collaborateur_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise erreur
    user = db.get(Collaborateur, collaborateur_id)
    if user is None:
        raise erreur
    return user


def require_role(role: Role):
    """Fabrique une dépendance qui exige un rôle précis.

    :param role: rôle exigé (ex. ``Role.office_manager``)
    :return: une dépendance FastAPI qui renvoie l'utilisateur ou lève 403
    """

    def checker(user: Collaborateur = Depends(get_current_user)) -> Collaborateur:
        if user.role != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission refusée")
        return user

    return checker
