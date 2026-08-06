# Epic Events CRM

Application CLI de gestion d'événements pour l'entreprise Epic Events. Permet de gérer les employés, clients, contrats et événements via un terminal, avec authentification JWT et traçabilité Sentry.

---

## Prérequis

- Python 3.13+
- PostgreSQL (en cours d'exécution)
- Un environnement virtuel Python

---

## Installation

```bash
# 1. Cloner le dépôt
git clone <url-du-repo>
cd projet_12_openclassrooms

# 2. Créer et activer l'environnement virtuel
python -m venv venv

# Windows
.\venv\Scripts\Activate.ps1

# Linux / macOS
source venv/bin/activate

# 3. Installer les dépendances
pip install -e .
```

---

## Configuration

Copier le fichier d'exemple et renseigner les variables :

```bash
cp .env.example .env
```

Contenu du `.env` :

```
DATABASE_URL=postgresql://user:password@localhost:5432/epicevents
SECRET_KEY=une_cle_secrete_aleatoire
SENTRY_DSN=https://xxxx@sentry.io/xxxx
```

| Variable         | Description                       |
| ---------------- | --------------------------------- |
| `DATABASE_URL` | URL de connexion PostgreSQL       |
| `SECRET_KEY`   | Clé de signature des tokens JWT  |
| `SENTRY_DSN`   | DSN du projet Sentry (monitoring) |

---

## Initialisation de la base de données

```bash
# Créer les tables
python main.py db init

# Insérer les données initiales (3 départements + compte admin)
python seed.py
```

Le compte admin créé par `seed.py` :

| Champ        | Valeur                   |
| ------------ | ------------------------ |
| Email        | `admin@epicevents.com` |
| Mot de passe | `Admin123`             |
| Département | `gestion`              |
| Rôle        | `manager`              |

---

## Authentification

```bash
# Connexion (génère un token JWT valable 8h)
python main.py login --email admin@epicevents.com --password Admin123

# Vérifier qui est connecté
python main.py whoami

# Déconnexion
python main.py logout
```

Le token est stocké dans `~/.epicevents_token`. Il expire automatiquement après 8 heures.

---

## Départements et permissions

L'application repose sur 3 départements avec des droits distincts :

| Département         | Droits                                                                                                  |
| -------------------- | ------------------------------------------------------------------------------------------------------- |
| **commercial** | Créer et modifier ses clients ; créer des événements sur ses contrats signés                       |
| **gestion**    | Gérer tous les employés ; créer et modifier tous les contrats ; assigner le support aux événements |
| **support**    | Lire toutes les données ; modifier les événements dont il est responsable                            |

> Tous les employés connectés peuvent lire (lister) les clients, contrats et événements.

---

## Commandes disponibles

### Employés

```bash
python main.py employee list                          # Lister tous les employés
python main.py employee create                        # Créer un employé standard (gestion uniquement)
python main.py employee create --role manager         # Créer un employé manager (gestion uniquement)
python main.py employee update <id> --name "Nom"     # Modifier un employé (gestion uniquement)
python main.py employee delete <id>                   # Supprimer un employé (manager gestion uniquement)
```

Options de `create` :

| Option           | Description                                |
| ---------------- | ------------------------------------------ |
| `--number`     | Numéro unique de l'employé (ex: EMP005)  |
| `--name`       | Nom complet                                |
| `--email`      | Adresse email                              |
| `--password`   | Mot de passe (saisi masqué, confirmé)    |
| `--department` | `commercial`, `support` ou `gestion` |
| `--role`       | `standard` (défaut) ou `manager`      |

---

### Clients

```bash
python main.py client list                            # Lister tous les clients
python main.py client list --mine                     # Uniquement mes clients (commercial)
python main.py client create                          # Créer un client (commercial uniquement)
python main.py client update <id> --name "Nom"       # Modifier un client (commercial responsable uniquement)
```

---

### Contrats

```bash
python main.py contract list                          # Lister tous les contrats
python main.py contract list --unsigned               # Contrats non signés
python main.py contract list --unpaid                 # Contrats avec solde restant
python main.py contract create                        # Créer un contrat (gestion uniquement)
python main.py contract update <id> --signed          # Signer un contrat (gestion ou commercial responsable)
python main.py contract update <id> --remaining 500   # Modifier le solde restant
```

---

### Événements

```bash
python main.py event list                             # Lister tous les événements
python main.py event list --no-support                # Événements sans support assigné
python main.py event list --mine                      # Mes événements (support)
python main.py event create                           # Créer un événement (commercial, contrat signé requis)
python main.py event update <id> --support-id <id>   # Assigner un support (gestion)
python main.py event update <id> --location "Lieu"   # Modifier un événement (support responsable ou gestion)
```

---

## Flux métier typique

```
1. [gestion]     Créer un employé commercial     → python main.py employee create
2. [commercial]  Créer un client                 → python main.py client create
3. [gestion]     Créer un contrat pour ce client → python main.py contract create
4. [gestion]     Signer le contrat               → python main.py contract update <id> --signed
5. [commercial]  Créer un événement              → python main.py event create
6. [gestion]     Assigner un support             → python main.py event update <id> --support-id <id>
7. [support]     Mettre à jour l'événement       → python main.py event update <id> --notes "..."
```

---

## Tests

```bash
# Lancer tous les tests
pytest

# Avec couverture de code
pytest --cov=epic_events --cov-report=term-missing
```

Les tests utilisent une base SQLite en mémoire (isolation totale, pas besoin de PostgreSQL). La fixture `session` dans `conftest.py` initialise automatiquement les données de test.

---

## Qualité du code

```bash
# Vérification du style (PEP8)
flake8 epic_events/
```

La longueur de ligne maximale est configurée à 119 caractères (`setup.cfg`).

---

## Architecture

```
projet_12_openclassrooms/
├── main.py                          # Point d'entrée CLI (Click)
├── seed.py                          # Données initiales (départements + admin)
├── setup.cfg                        # Config flake8 et pytest
├── .env                             # Variables d'environnement (non versionné)
├── .env.example                     # Exemple de configuration
└── epic_events/
    ├── auth/
    │   └── auth.py                  # JWT : création, lecture, décorateurs @require_auth / @require_role
    ├── models/
    │   ├── base.py                  # Engine SQLAlchemy + Base déclarative
    │   ├── department.py            # Modèle Department
    │   ├── employee.py              # Modèle Employee (hash Argon2)
    │   ├── client.py                # Modèle Client
    │   ├── contract.py              # Modèle Contract
    │   └── event.py                 # Modèle Event
    ├── controllers/
    │   ├── employee_controller.py   # Logique métier employés
    │   ├── client_controller.py     # Logique métier clients
    │   ├── contract_controller.py   # Logique métier contrats
    │   └── event_controller.py      # Logique métier événements
    ├── views/
    │   ├── employee_view.py         # Commandes Click + affichage Rich (employés)
    │   ├── client_view.py           # Commandes Click + affichage Rich (clients)
    │   ├── contract_view.py         # Commandes Click + affichage Rich (contrats)
    │   └── event_view.py            # Commandes Click + affichage Rich (événements)
    └── tests/
        ├── conftest.py              # Fixture SQLite en mémoire
        └── test_*.py                # Tests unitaires (42 tests)
```

---

## Stack technique

| Technologie          | Usage                                     |
| -------------------- | ----------------------------------------- |
| Python 3.13          | Langage principal                         |
| Click 8              | Interface en ligne de commande            |
| SQLAlchemy 2.0       | ORM avec annotations`Mapped[T]`         |
| PostgreSQL           | Base de données production               |
| SQLite               | Base de données tests (en mémoire)      |
| PyJWT                | Génération et validation des tokens JWT |
| Argon2 (argon2-cffi) | Hachage sécurisé des mots de passe      |
| Rich                 | Affichage coloré dans le terminal        |
| Sentry SDK           | Monitoring des erreurs et audit métier   |
| pytest               | Tests unitaires                           |
| flake8               | Qualité et formatage du code             |
