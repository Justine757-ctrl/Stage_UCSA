# Stage_UCSA

Application web de gestion des stages académiques et professionnels de l'Université Catholique Saint-Augustin de Lomé (UCSA-Lomé, établissement fictif du scénario pédagogique). Elle centralise les campagnes de stage, les offres, les candidatures, la vérification administrative, les décisions des entreprises, les affectations et les conventions de stage. Le projet est réalisé dans le cadre de l'UE GES1541, année universitaire 2026-2027.

**Équipe :** OGUNJIMI Théophile-Douglas, FEDA Makafui Justine.

## Prérequis

- Python 3.12
- Node.js 22 (22.22.2 minimum) ou 24 (24.15 minimum), et npm
- Docker Desktop (fournit PostgreSQL 16)
- Git

## Installation

Ouvrir un terminal dans le dossier où placer le projet.

1. Cloner le dépôt :
   ```bash
   git clone https://github.com/Justine757-ctrl/Stage_UCSA.git
   cd Stage_UCSA
   ```
2. Copier `.env.example` en `.env` à la racine, puis remplacer `SECRET_KEY` (au moins 32 caractères) et `DB_PASSWORD`. Le fichier `.env` ne doit jamais être versionné.
   ```bash
   # Windows (PowerShell) : Copy-Item .env.example .env
   cp .env.example .env
   ```
3. Démarrer PostgreSQL. La base `stage_ucsa` est créée automatiquement, sur le port 5433 :
   ```bash
   docker compose up -d
   ```
   Sans Docker : créer soi-même l'utilisateur et la base indiqués dans `.env`, et mettre `DB_PORT=5432`. L'utilisateur doit avoir le droit `CREATEDB` pour lancer les tests.
4. Installer le backend :
   ```bash
   cd backend
   python -m venv .venv

   # Windows
   .venv\Scripts\activate
   # Linux / macOS
   source .venv/bin/activate

   pip install -r requirements.txt
   python manage.py migrate
   ```
5. Installer le frontend, dans un second terminal ouvert à la racine du projet :
   ```bash
   cd frontend
   npm ci
   ```

## Données de démonstration

Depuis `backend`, avec l'environnement virtuel activé :

```bash
python manage.py seed_demo --mot-de-passe "un-mot-de-passe-temporaire"
```

Cette commande crée les comptes fictifs `responsable` et `etudiant1` à `etudiant5`, et une campagne ouverte. Elle ne fonctionne qu'avec `DEBUG=True`. Pour accéder à l'administration Django, créer un compte avec `python manage.py createsuperuser`.

## Lancement

| Partie | Dossier | Commande | Adresse |
| --- | --- | --- | --- |
| Backend | `backend` | `python manage.py runserver` | http://localhost:8000/api/campagnes/ (connexion requise) |
| Administration | – | – | http://localhost:8000/admin/ |
| Frontend | `frontend` | `npm run dev` | http://localhost:5173/ |

## Tests

```bash
# Dans backend (PostgreSQL doit être démarré)
pytest

# Dans frontend
npm test
```

## Principales routes de l'API

| Méthode et route | Accès | Rôle |
| --- | --- | --- |
| `POST /api/auth/connexion/` | Public | Obtenir les jetons |
| `POST /api/auth/rafraichir/` | Public | Renouveler le jeton d'accès |
| `POST /api/auth/deconnexion/` | Connecté | Terminer la session (`refresh` obligatoire) |
| `GET /api/auth/moi/` | Connecté | Utilisateur et rôle |
| `GET /api/campagnes/` | Connecté | Lister les campagnes |
| `POST /api/campagnes/` | Responsable | Créer une campagne |
| `POST /api/campagnes/<id>/etat/` | Responsable | Planifier, ouvrir, fermer, archiver |
| `GET /api/campagnes/<id>/historique/` | Responsable | Historique des changements d'état |

## Technologies utilisées

- Frontend : React, Vite, React Router, Axios.
- Backend : Python, Django, Django REST Framework.
- Base de données : PostgreSQL 16.
- Authentification : JWT (Simple JWT).
- Tests : pytest, pytest-django, Vitest, Testing Library.
- Versionnement : Git.

## Usage de l'IA

**Outils :** Assistant d'intelligence artificielle (Claude).

**Usage :**
- mise en page des documents de conception, brouillon des récits utilisateur et des critères d'acceptation, réflexion sur l'architecture ;
- analyse du dépôt, puis génération de code et de tests : correction de la déconnexion, cycle de vie des campagnes, squelette React, commande `seed_demo` et ce README. Ces commits portent la mention `Co-Authored-By: Claude`.

**Retenu :** Les propositions pertinentes, relues, corrigées et validées par les membres de l'équipe.

**Rejeté :** Les propositions incorrectes, non adaptées aux besoins du projet ou dépassant le périmètre fonctionnel défini.

**Validation :** L'équipe reste responsable du code produit, des choix techniques et des documents livrés. Aucune donnée confidentielle n'a été transmise à un service externe.
