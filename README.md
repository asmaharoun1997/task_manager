# Task Manager — API REST conteneurisée multi-services

Application de gestion de tâches démontrant une **stack Docker multi-services**
orchestrée par Docker Compose, avec base de données persistante, reverse proxy,
tests automatisés et pipeline **CI/CD GitHub Actions**.

Projet d'entraînement DevOps : il part d'un simple conteneur Flask et monte en
complexité par paliers (voir la feuille de route en bas).

## Architecture

```
                  http://localhost:8080
                           │
                  ┌────────▼────────┐
                  │  Nginx (proxy)  │   reverse proxy, port 80
                  └────────┬────────┘
                           │  réseau interne Docker
                  ┌────────▼────────┐
                  │   API Flask     │   gunicorn, port 5000
                  │  (CRUD /tasks)  │
                  └────────┬────────┘
                           │
                  ┌────────▼────────┐
                  │  PostgreSQL 16  │   volume persistant (db_data)
                  └─────────────────┘
```

Les trois services tournent dans des conteneurs séparés, sur un réseau privé créé
par Compose. Seul Nginx expose un port vers l'extérieur. L'API ne démarre qu'une
fois la base déclarée « saine » (`healthcheck` + `depends_on: condition`).

## Stack technique

- **API** : Python 3.11, Flask, Flask-SQLAlchemy, gunicorn
- **Base de données** : PostgreSQL 16 (volume persistant)
- **Reverse proxy** : Nginx
- **Orchestration** : Docker Compose
- **Tests** : PyTest
- **CI/CD** : GitHub Actions (lint ruff + tests + build de l'image)

## Arborescence

```
task-manager/
├── docker-compose.yml        # orchestration des 3 services
├── .env.example              # modèle de variables d'environnement
├── Makefile                  # raccourcis (make up / down / test...)
├── .gitignore
├── README.md
├── api/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── wsgi.py               # point d'entrée gunicorn
│   ├── app/
│   │   ├── __init__.py       # application factory
│   │   ├── models.py         # modèle SQLAlchemy (Task)
│   │   └── routes.py         # endpoints REST
│   └── tests/
│       └── test_api.py       # tests PyTest
├── nginx/
│   └── default.conf          # configuration du reverse proxy
└── .github/
    └── workflows/
        └── ci.yml            # pipeline CI/CD
```

## Démarrage

Prérequis : Docker et Docker Compose installés.

```bash
cp .env.example .env          # puis renseigner POSTGRES_PASSWORD
docker compose up -d --build  # ou : make up
```

L'API est alors accessible **via le proxy** sur http://localhost:8080.

## Utilisation de l'API

```bash
# Vérifier la santé du service
curl http://localhost:8080/health

# Créer une tâche
curl -X POST http://localhost:8080/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Apprendre Docker Compose"}'

# Lister les tâches
curl http://localhost:8080/tasks

# Marquer une tâche comme faite (id = 1)
curl -X PUT http://localhost:8080/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"done": true}'

# Supprimer une tâche
curl -X DELETE http://localhost:8080/tasks/1
```

| Méthode | Route          | Description              |
|---------|----------------|--------------------------|
| GET     | `/health`      | Sonde de santé           |
| GET     | `/tasks`       | Liste les tâches         |
| POST    | `/tasks`       | Crée une tâche           |
| GET     | `/tasks/{id}`  | Détail d'une tâche       |
| PUT     | `/tasks/{id}`  | Met à jour une tâche     |
| DELETE  | `/tasks/{id}`  | Supprime une tâche       |

## Tests

```bash
make test
# ou, en local sans Docker :
cd api && pip install -r requirements.txt && pytest -q
```

## CI/CD

À chaque `push` ou `pull request` sur `main`, GitHub Actions exécute
automatiquement : analyse statique (ruff), tests (pytest), puis build de l'image
Docker (uniquement si les tests passent).

## Persistance

Les données PostgreSQL survivent aux redémarrages grâce au volume `db_data`.
Pour tout réinitialiser (efface la base) : `make clean`.

## Sécurité

- Aucun secret versionné : les identifiants vivent dans `.env`, exclu via
  `.gitignore`. Le dépôt ne contient que `.env.example`.
- Un seul port exposé vers l'extérieur (le proxy) ; API et base restent sur le
  réseau interne.

## Feuille de route (entraînement par paliers)

- [x] **Niveau 1** — Stack multi-services (API + PostgreSQL + Nginx) via Compose
- [x] **Niveau 2** — Tests PyTest + pipeline CI/CD GitHub Actions
- [ ] **Niveau 3** — Manifests **Kubernetes** (Deployment, Service, Ingress, Secret)
- [ ] **Niveau 4** — Supervision **Prometheus + Grafana** (métriques, dashboards)
- [ ] **Bonus** — Publication de l'image sur un registre (GHCR / Docker Hub)
