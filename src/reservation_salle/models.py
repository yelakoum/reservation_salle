"""Modèles SQLAlchemy : Collaborateur, Salle et Reservation."""

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from reservation_salle.database import Base


# ---------- Les énumérations : une liste de valeurs autorisées ----------

class Role(str, enum.Enum):
    """Rôle d'un utilisateur."""

    collaborateur = "collaborateur"
    office_manager = "office_manager"


class StatutSalle(str, enum.Enum):
    """État administratif d'une salle (une salle bloquée n'est pas réservable)."""

    disponible = "disponible"
    bloquee = "bloquee"


# ---------- Table des collaborateurs ----------

class Collaborateur(Base):
    """Utilisateur de l'application."""

    __tablename__ = "collaborateurs"          # nom de la table dans la base

    id: Mapped[int] = mapped_column(primary_key=True)        # clé primaire
    nom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)  # 2 comptes ne peuvent pas avoir le même email
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))   # jamais le mot de passe en clair !
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.collaborateur)

    # lien : « les réservations de ce collaborateur »
    reservations: Mapped[list["Reservation"]] = relationship(back_populates="collaborateur")


# ---------- Table des salles ----------

class Salle(Base):
    """Salle de réunion."""

    __tablename__ = "salles"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    capacite: Mapped[int]
    statut: Mapped[StatutSalle] = mapped_column(Enum(StatutSalle), default=StatutSalle.disponible)

    # si on supprime la salle, ses réservations sont supprimées aussi
    reservations: Mapped[list["Reservation"]] = relationship(
        back_populates="salle", cascade="all, delete-orphan"
    )


# ---------- Table des réservations ----------

class Reservation(Base):
    """Réservation d'une salle par un collaborateur sur [date_debut, date_fin[."""

    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True)
    salle_id: Mapped[int] = mapped_column(ForeignKey("salles.id"))                  # clé étrangère vers salles
    collaborateur_id: Mapped[int] = mapped_column(ForeignKey("collaborateurs.id"))  # clé étrangère vers collaborateurs
    date_debut: Mapped[datetime] = mapped_column(DateTime)
    date_fin: Mapped[datetime] = mapped_column(DateTime)

    salle: Mapped["Salle"] = relationship(back_populates="reservations")
    collaborateur: Mapped["Collaborateur"] = relationship(back_populates="reservations")
