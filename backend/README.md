# 🚗 SHAREWAY — IFRI_comotorage

> Application web de covoiturage universitaire pour les étudiants de l'IFRI (Université d'Abomey-Calavi)  
> Projet Intégrateur PIL1 — 2024-2025

![Python](https://img.shields.io/badge/Python-3.11+-4f46e5)
![Django](https://img.shields.io/badge/Django-4.2-092e20)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange)

---

## 📋 Table des matières

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Architecture](#architecture)
4. [Prérequis](#prérequis)
5. [Installation](#installation)
6. [Lancement](#lancement)
7. [API Reference](#api-reference)
8. [Tests](#tests)
9. [Structure du projet](#structure-du-projet)
10. [Équipe](#équipe)

---

## Présentation

**SHAREWAY** met en relation les étudiants de l'IFRI souhaitant partager leurs trajets quotidiens entre leur domicile et le campus. Chaque utilisateur crée un profil, publie ou recherche des offres et demandes de covoiturage. Un algorithme de matching basé sur la **proximité géographique** (formule de Haversine) et la **compatibilité horaire** propose automatiquement les meilleures combinaisons conducteur-passager. Une **messagerie temps réel** (WebSocket) permet de coordonner les détails.

---

## Fonctionnalités

| Module | Fonctionnalités |
|--------|----------------|
| **Comptes** | Inscription, connexion JWT, profil, photo, rôle conducteur/passager |
| **Trajets** | Publication offres/demandes, recherche, filtres, récurrence par jour |
| **Matching** | Algorithme Haversine + scoring géo-temporel, acceptation/refus |
| **Messagerie** | Chat temps réel WebSocket, historique complet, suppression |
| **Notifications** | Push en temps réel, badges, marquer comme lu |

---

## Architecture

```
Client (HTML/CSS/JS)
        |  HTTP REST  |  WebSocket
        v             v
  Django REST API   Django Channels
        |
        v
  MySQL / PostgreSQL        Redis (Channel Layer)
```

- **Frontend**  : HTML5, CSS3, JavaScript Vanilla — mobile-first
- **Backend**   : Python 3.11 + Django 4.2 + Django REST Framework
- **Auth**      : JWT (SimpleJWT) — Access 2h / Refresh 7 jours
- **Temps réel**: Django Channels 4 + Redis
- **BDD**       : MySQL 8+ (ou PostgreSQL 15+)

---

## Prérequis

| Outil | Version minimale |
|-------|-----------------|
| Python | 3.11+ |
| pip | 23+ |
| MySQL | 8.0+ |
| Redis | 7.0+ |

---

## Installation

### 1 — Cloner le dépôt

```bash
git clone https://github.com/IFRI-UAC/PIL1_2425_[GROUPE].git
cd PIL1_2425_[GROUPE]
```

### 2 — Environnement Python

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows
pip install -r requirements.txt
```

### 3 — Variables d'environnement

```bash
cp .env.example .env
# Editer .env : SECRET_KEY, DB_PASSWORD, etc.
```

### 4 — Base de données

```bash
# Créer la base et les tables
mysql -u root -p < database/schema.sql

# Appliquer les migrations Django
python manage.py migrate

# Créer l'administrateur
python manage.py createsuperuser
```

### 5 — Redis

```bash
# Ubuntu/Debian
sudo apt install redis-server && sudo systemctl start redis

# macOS
brew install redis && brew services start redis

# Vérifier
redis-cli ping    # doit répondre PONG
```

---

## Lancement

### Développement

```bash
# Backend
source venv/bin/activate
python manage.py runserver
# -> http://127.0.0.1:8000
# -> http://127.0.0.1:8000/admin  (interface admin)

# Frontend : ouvrir dans le navigateur
# frontend/pages/Chargement.html
# Ou avec Live Server (VS Code) sur http://127.0.0.1:5500
```

### Production

```bash
# Serveur ASGI (WebSocket + HTTP)
daphne -b 0.0.0.0 -p 8000 shareway_project.asgi:application
```

---

## API Reference

Toutes les routes (sauf inscription/connexion) nécessitent le header :
```
Authorization: Bearer <access_token>
```

### Comptes — /api/auth/

| Méthode | Endpoint | Description | Auth |
|---------|----------|-------------|------|
| POST | /api/auth/inscription/ | Créer un compte | Non |
| POST | /api/auth/connexion/ | Connexion + tokens JWT | Non |
| POST | /api/auth/deconnexion/ | Révoquer le refresh token | Oui |
| POST | /api/auth/token/refresh/ | Renouveler l'access token | Non |
| GET | /api/auth/profil/ | Voir son profil | Oui |
| PATCH | /api/auth/profil/ | Modifier son profil | Oui |
| PATCH | /api/auth/profil/completer/ | Photo, genre, rôle, véhicule | Oui |
| POST | /api/auth/changer-mdp/ | Changer le mot de passe | Oui |
| POST | /api/auth/reinit-mdp/ | Réinitialisation par email | Non |

Exemple inscription :
```json
POST /api/auth/inscription/
{
  "nom": "DIALLO",
  "prenom": "Fatoumata",
  "email": "fatoumata@etud.ifri-uac.bj",
  "telephone": "+22997000001",
  "password": "shareway2025",
  "password2": "shareway2025"
}
```

### Trajets — /api/trajets/

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/trajets/ | Lister les trajets actifs |
| POST | /api/trajets/ | Publier un trajet |
| GET | /api/trajets/<id>/ | Détail d'un trajet |
| PATCH | /api/trajets/<id>/ | Modifier un trajet |
| DELETE | /api/trajets/<id>/ | Annuler un trajet |
| GET | /api/trajets/mes-trajets/ | Mes trajets |

Filtres : ?type=offre, ?type=demande, ?date=2025-06-10

### Matching — /api/matching/

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/matching/ | Mes matchings |
| GET | /api/matching/<id>/ | Détail d'un matching |
| POST | /api/matching/<id>/action/ | Accepter ou refuser |
| POST | /api/matching/calculer/ | Lancer le matching pour un trajet |

Algorithme de scoring :
```
score = (1 - dist_normalisee) x 0.60 + (1 - ecart_horaire_normalise) x 0.40
Seuil distance : 2 km (Haversine)
Seuil horaire  : +/- 30 minutes
Score max      : 100
```

### Messagerie — /api/messages/

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/messages/conversations/ | Mes conversations |
| GET | /api/messages/conversations/<id>/messages/ | Historique |
| POST | /api/messages/conversations/<id>/envoyer/ | Envoyer |
| DELETE | /api/messages/<id>/ | Supprimer (5 min max) |

WebSocket :
```
ws://localhost:8000/ws/chat/<conv_id>/?token=<access_token>
```

### Notifications — /api/notifications/

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/notifications/ | Mes notifications |
| GET | /api/notifications/?non_lues=1 | Non lues seulement |
| GET | /api/notifications/compteur/ | Badge (nb non lues) |
| POST | /api/notifications/<id>/lire/ | Marquer comme lu |
| POST | /api/notifications/tout-lire/ | Tout marquer lu |

---

## Tests

```bash
# Tests unitaires de l'algorithme (sans BDD requise)
pytest apps/matching/tests.py -v

# Tous les tests
pytest --ds=shareway_project.settings -v
```

Tests inclus dans apps/matching/tests.py :
- TestHaversine : 4 cas (meme point, Cotonou-IFRI, proche, eloigne)
- TestEcartMinutes : 5 cas (meme heure, 15/30 min, symetrie, seuil)
- TestCalculerScore : 5 cas (parfait, mediocre, bornes, poids geo, croissance)

---

## Structure du projet

```
PIL1_2425_[GROUPE]/
|
|-- README.md
|
|-- frontend/
|   |-- css/
|   |   +-- global.css              Palette + composants UI
|   |-- js/
|   |   |-- nav.js                  Sidebar partagee
|   |   +-- sidebar.js              Burger responsive
|   +-- pages/
|       |-- Chargement.html         Splash screen
|       |-- 1erePage.html           Landing page
|       |-- Connexion.html
|       |-- Inscription.html
|       |-- CompletionProfil.html   Stepper profil + role
|       |-- Accueil.html            Dashboard
|       |-- Recherches.html         Recherche + matching
|       |-- Publier.html            Publication trajet
|       |-- Messagerie.html         Chat temps reel
|       |-- Notifications.html
|       |-- Profil.html
|       |-- Parametres.html
|       +-- MotDePasseOublie.html
|
|-- backend/
|   |-- requirements.txt
|   |-- manage.py
|   |-- .env.example
|   |-- shareway_project/
|   |   |-- settings.py
|   |   |-- urls.py
|   |   |-- asgi.py                 WebSocket ASGI
|   |   +-- wsgi.py
|   +-- apps/
|       |-- accounts/               Utilisateurs + Vehicules
|       |-- trajets/                Offres et Demandes
|       |-- matching/               Algorithme Haversine + scoring
|       |-- messagerie/             Chat + WebSocket Consumer
|       +-- notifications/          Push notifications
|
+-- database/
    +-- schema.sql                  7 tables + index + fixtures
```

---

## Équipe

| Membre | Filière | Contribution principale |
|--------|---------|------------------------|
| [Nom 1] | IA | Algorithme de matching, Backend |
| [Nom 2] | GL | Architecture Django, BDD |
| [Nom 3] | IM | Frontend, Design UI/UX |
| [Nom 4] | SE&IoT | WebSocket, Temps réel |
| [Nom 5] | SI | Tests, Documentation |

**Encadrants :** M. Armand ACCROMBESSI · Mme Maryse GAHOU · M. Ratheil HOUNDJI  
**Supervision :** M. Ratheil HOUNDJI  
**Institution :** IFRI — Université d'Abomey-Calavi — Bénin
