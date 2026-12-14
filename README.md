# Réservation de salles

API FastAPI de réservation de salles de réunion (SQLAlchemy, Alembic, uv).

## Démarrage

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn reservation_salle.main:app --reload
```

- Documentation interactive : http://localhost:8000/docs
- Santé : http://localhost:8000/health

## Tests

```bash
uv run pytest
```

## Documentation (Sphinx)

```bash
cd docs && uv run make html        # Linux / macOS
uv run sphinx-build -M html docs docs/_build   # tous systèmes
```

## Conteneur

```bash
podman build -t reservation_salle .
podman run --rm -it -p 8000:8000 reservation_salle
```

## Configuration (variables d'environnement)

| Variable | Rôle | Défaut |
|---|---|---|
| `DATABASE_URL` | URL SQLAlchemy de la base | `sqlite:///./reservation_salle.db` |
| `SECRET_KEY` | Clé de signature des jetons JWT | valeur de développement, **à changer en production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée de validité d'un jeton | `60` |

## Choix d'authentification et de rôles

- **Mot de passe** : hash PBKDF2-HMAC-SHA256 salé (bibliothèque standard), jamais stocké en clair.
- **Jeton** : JWT signé HS256 avec `SECRET_KEY`, contenant l'id du collaborateur et une expiration.
- **Rôles** : attribut `role` (énumération `collaborateur` / `office_manager`) sur le collaborateur.
  Deux rôles fixes ne justifient pas de tables role/permission.
  Les routes de gestion des salles utilisent `require_role(Role.office_manager)` ;
  l'annulation d'une réservation vérifie dans la route que l'utilisateur est le titulaire ou l'office manager.
