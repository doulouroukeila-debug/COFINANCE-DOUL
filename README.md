# COFINANCE CI — Plateforme de Microfinance et Assurance Mobile

Plateforme digitale de gestion de microcrédits, d'assurance mobile et de support client en temps réel.

## Stack technique

- Python 3.11+ / Django 5.x / Django REST Framework
- WebSocket (Django Channels / Daphne)
- JWT (djangorestframework-simplejwt)
- Documentation API : drf-spectacular (Swagger / Redoc)

## Installation

```bash
# Cloner le dépôt
git clone <votre-depot>
cd cofinance

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py migrate

# Charger les données de démonstration
python manage.py seed_db

# Lancer le serveur de développement
python manage.py runserver
```

## Utilisateurs de démonstration

| Rôle       | Identifiant | Mot de passe |
|------------|-------------|-------------|
| Admin      | admin       | admin123    |
| Agent      | agent1      | agent123    |
| Agent      | agent2      | agent123    |
| Client     | fatou       | client123   |
| Client     | mamadou     | client123   |
| Client     | aicha       | client123   |
| Client     | kouame      | client123   |
| Client     | marie       | client123   |

## Documentation API

Une fois le serveur lancé :

- Interface Swagger : http://localhost:8000/api/docs/
- Interface Redoc : http://localhost:8000/api/redoc/
- Schéma OpenAPI : http://localhost:8000/api/schema/

## Interface Web

La plateforme est accessible via une interface web unique à l'URL :

**http://localhost:8000/**

Fonctionnalités disponibles selon le rôle :
- **Client** : Soumettre des crédits, voir ses remboursements, souscrire une assurance, notifications
- **Agent** : Traiter les demandes de crédit, enregistrer des paiements, tableau de bord
- **Admin** : Accès complet + tableau de bord avec KPIs

## Chat en temps réel

Le chat est accessible directement depuis l'interface web ou à l'URL : http://localhost:8000/api/chat/support/

Pour tester le chat en temps réel :
1. Ouvrir un onglet connecté en tant que **client**
2. Ouvrir un second onglet (ou navigateur) connecté en tant qu'**agent**
3. Le client crée une conversation ; l'agent voit la nouvelle conversation dans sa liste
4. Les messages apparaissent en temps réel via WebSocket

## Structure du projet

```
cofinance/
├── accounts/       # Authentification, profils utilisateurs (3 rôles)
├── credits/        # Gestion des demandes de microcrédit
├── repayments/     # Suivi des remboursements et paiements
├── insurance/      # Produits d'assurance et souscriptions
├── notifications/  # Système de notifications in-app
├── chat/           # Chat en temps réel (WebSocket)
├── dashboard/      # Tableau de bord administrateur
├── templates/      # Templates HTML
├── static/         # Fichiers statiques
├── core/           # Point d'entrée de l'interface web
└── cofinance/      # Configuration Django (settings, urls, asgi)
```

## Modules fonctionnels

1. **Authentification & Profils** — JWT, 3 rôles (Client, Agent, Admin)
2. **Microcrédits** — Dépôt, workflow 4 étapes, scoring, échéancier
3. **Remboursements** — Paiements, historique, pénalités de retard
4. **Assurance mobile** — Catalogue, souscription, alertes expiration
5. **Notifications** — Alertes in-app, marquage lu/non-lu
6. **Chat temps réel** — WebSocket, historique, assignation agent
7. **Dashboard** — KPIs temps réel (crédits, recouvrement, support)

## Base de données

- Développement : SQLite (par défaut)
- Production : PostgreSQL (configurable via variables d'environnement)

Variables d'environnement pour PostgreSQL :
```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=cofinance
DB_USER=postgres
DB_PASSWORD=***
DB_HOST=localhost
DB_PORT=5432
```

## API — Endpoints principaux

### Authentification
- `POST /api/auth/login/` — Obtenir un token JWT
- `POST /api/auth/refresh/` — Rafraîchir le token
- `POST /api/auth/register/` — Créer un compte client
- `GET/PATCH /api/auth/profile/` — Profil utilisateur

### Crédits
- `GET /api/credits/requests/` — Liste des demandes
- `POST /api/credits/requests/` — Créer une demande
- `GET /api/credits/requests/{id}/` — Détail + échéancier
- `POST /api/credits/requests/{id}/update_status/` — Changer le statut

### Remboursements
- `GET /api/repayments/payments/` — Liste des paiements
- `POST /api/repayments/payments/` — Enregistrer un paiement
- `GET /api/repayments/history/` — Historique client
- `GET /api/repayments/schedules/` — Échéanciers de l'utilisateur

### Assurance
- `GET /api/insurance/products/` — Catalogue des produits
- `POST /api/insurance/subscriptions/` — Souscrire
- `GET /api/insurance/subscriptions/` — Mes souscriptions

### Notifications
- `GET /api/notifications/` — Mes notifications
- `POST /api/notifications/{id}/read/` — Marquer comme lu
- `GET /api/notifications/unread-count/` — Nombre non lues

### Chat
- `GET /api/chat/conversations/` — Mes conversations
- `POST /api/chat/conversations/` — Créer une conversation
- `POST /api/chat/conversations/{id}/assign/` — Assigner un agent
- `POST /api/chat/conversations/{id}/close/` — Fermer
- `GET /api/chat/messages/?conversation={id}` — Messages d'une conversation
- `POST /api/chat/messages/` — Envoyer un message

### Dashboard (agents et admins)
- `GET /api/dashboard/?days=30&agent=X&region=Abidjan` — KPIs agrégés

## Licence

Propriété de COFINANCE CI — Tous droits réservés.
