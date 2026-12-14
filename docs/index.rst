Réservation de salles — documentation
=====================================

API FastAPI de réservation de salles de réunion. La documentation interactive
des routes (Swagger UI) est générée par FastAPI sur ``/docs`` ; cette
documentation Sphinx décrit le code Python.

Choix d'authentification
------------------------

* **Mot de passe** : stocké hashé avec PBKDF2-HMAC-SHA256 et un sel aléatoire
  (bibliothèque standard ``hashlib``), jamais en clair.
* **Jeton** : JWT signé HS256 (clé ``SECRET_KEY`` en variable d'environnement),
  valable 60 minutes, contenant l'identifiant du collaborateur.
* **Rôles** : attribut ``role`` du collaborateur (énumération ``collaborateur`` /
  ``office_manager``) ; deux rôles fixes ne justifient pas de tables
  role/permission. Les routes de gestion des salles utilisent la dépendance
  ``require_role(Role.office_manager)`` ; l'annulation compare le rôle dans la route.

.. toctree::
   :maxdepth: 2
   :caption: Modules

   modules
