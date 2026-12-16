# Stage_UCSA

Application web de gestion des stages académiques et professionnels de l'Université Catholique Saint-Augustin de Lomé (UCSA-Lomé, établissement fictif du scénario pédagogique). Elle centralise les campagnes de stage, les offres, les candidatures, la vérification administrative, les décisions des entreprises, les affectations et les conventions de stage. Le projet est réalisé dans le cadre de l'UE GES1541, année universitaire 2026-2027.

**Équipe :** OGUNJIMI Théophile-Douglas, FEDA Makafui Justine.

## Prérequis

- Python 3.12
- Node.js 20 et npm
- PostgreSQL 16
- Git

## Installation

1. Cloner le dépôt :
   ```bash
   git clone <git@github.com:Justine757-ctrl/Stage_UCSA.git>
   cd stage-ucsa
   ```
2. Créer une base de données PostgreSQL vide nommée `stage_ucsa`.
3. Copier le fichier `.env.example` en `.env` et compléter les variables d'environnement.
4. Installer les dépendances du backend :
   ```bash
   cd backend
   python -m venv .venv
   ```
   Activer l'environnement virtuel :
   ```bash
   # Windows
   .venv\Scripts\activate

   # Linux / macOS
   source .venv/bin/activate
   ```
   Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
5. Installer les dépendances du frontend :
   ```bash
   cd ../frontend
   npm install
   ```

## Lancement et tests

**Backend :**
```bash
cd backend
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

API disponible sur : http://localhost:8000/api/

Documentation API : http://localhost:8000/api/docs/

**Frontend :**

Dans un second terminal :
```bash
cd frontend
npm run dev
```

Interface disponible sur : http://localhost:5173/

**Tests backend :**
```bash
cd backend
pytest
```

**Tests frontend :**
```bash
cd frontend
npm test
```

## Technologies utilisées

- Frontend : React, Vite, React Router, Axios.
- Backend : Python, Django, Django REST Framework.
- Base de données : PostgreSQL 16.
- Authentification : JWT (Simple JWT).
- Tests : pytest, pytest-django
- Versionnement : Git.

## Usage de l'IA

**Outil :** Assistant d'intelligence artificielle.

**Usage :** Aide à la   mise en page des document de conception . aid  à la rédaction du brouillon des recits utilisateur er critère d' acceptation. et à la réflexion sur l' achitecture de  developpement 
**Retenu :** Les propositions pertinentes, relues, corrigées et validées par les membres de l'équipe.

**Rejeté :** Les propositions incorrectes, non adaptées aux besoins du projet ou dépassant le périmètre fonctionnel défini.

**Validation :** L'équipe reste responsable du code produit, des choix techniques et des documents livrés. Aucune donnée confidentielle n'a été transmise à un service externe.