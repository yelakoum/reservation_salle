# Utiliser une image contenant déjà Python et uv
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Définir le répertoire de travail à l'intérieur du conteneur
WORKDIR /app

# Copier tous les fichiers du répertoire courant sur la machine hôte vers le répertoire /app dans le conteneur
COPY . /app

# Installer les dépendances du projet définies dans le fichier pyproject.toml
RUN uv sync --frozen

# Appliquer les migrations de la base de données
RUN uv run alembic upgrade head

# Exposer le port de l'API
EXPOSE 8000

# Définir la commande par défaut à exécuter lorsque le conteneur démarre
CMD ["uv", "run", "uvicorn", "reservation_salle.main:app", "--host", "0.0.0.0", "--port", "8000"]
