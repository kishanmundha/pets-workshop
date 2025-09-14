# Project Overview

Full-stack sample app combining a Flask REST API (Python) with an Astro + Svelte front end.

## Directory Structure (Key Paths)

```
.
├── server/                      # Flask API + SQLite DB
│   ├── app.py
│   ├── dogshelter.db            # SQLite database (created at runtime)
│   ├── requirements.txt
│   ├── test_app.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── breed.py
│   │   ├── dog.py
│   │   ├── breeds.csv           # Seed data
│   │   └── dogs.csv             # Seed data
│   └── utils/
│       └── seed_database.py
├── client/                      # Astro (SSR) front end
│   ├── astro.config.mjs
│   ├── package.json
│   ├── src/
│   │   ├── middleware.ts        # API proxy middleware
│   │   ├── layouts/
│   │   ├── pages/
│   │   └── components/
│   ├── e2e-tests/               # Playwright tests
│   └── Dockerfile
├── scripts/
│   ├── start-app.sh             # Starts API + client (dev)
│   └── start-app.ps1
└── AGENTS.md
```

## Tech Stack

- Backend: Flask, Flask-SQLAlchemy, Flask-CORS ([server/app.py](server/app.py), [server/models/__init__.py](server/models/__init__.py))
- ORM: SQLAlchemy models ([server/models/dog.py](server/models/dog.py), [server/models/breed.py](server/models/breed.py))
- Database: SQLite file at `server/dogshelter.db`
- Front End: Astro SSR + Svelte + Tailwind CSS ([client/astro.config.mjs](client/astro.config.mjs))
- API Proxy: Astro middleware ([client/src/middleware.ts](client/src/middleware.ts)) uses env `API_SERVER_URL`
- E2E Testing: Playwright ([client/playwright.config.ts](client/playwright.config.ts))
- Unit Testing (API): unittest + mocks ([server/test_app.py](server/test_app.py))
- Seeding Utilities: ([server/utils/seed_database.py](server/utils/seed_database.py))
- Container Dev: Dev Container (Debian Bullseye) ([.devcontainer/devcontainer.json](.devcontainer/devcontainer.json))
- Client Container Build: ([client/Dockerfile](client/Dockerfile))

## Database Location

SQLite file: `server/dogshelter.db` (created automatically when Flask app starts via SQLAlchemy `create_all()` in [server/models/__init__.py](server/models/__init__.py)).

## Data Model (Schema)

Tables created from models:

### breeds
| Column       | Type        | Constraints                |
|--------------|-------------|----------------------------|
| id           | Integer     | PK                         |
| name         | String(100) | NOT NULL, UNIQUE           |
| description  | Text        | Nullable                   |

Model: [server/models/breed.py](server/models/breed.py)

### dogs
| Column        | Type                       | Constraints                       |
|---------------|----------------------------|-----------------------------------|
| id            | Integer                    | PK                                |
| name          | String(100)                | NOT NULL                          |
| breed_id      | Integer (FK breeds.id)     | Nullable (no explicit NOT NULL)   |
| age           | Integer                    | Nullable                          |
| gender        | String(10)                 | Validated ('Male','Female','Unknown') |
| description   | Text                       | Nullable                          |
| status        | Enum(AVAILABLE, ADOPTED, PENDING) | Default AVAILABLE         |
| intake_date   | DateTime                   | Default now                       |
| adoption_date | DateTime                   | Nullable                          |

Enum + model: [server/models/dog.py](server/models/dog.py)

Validation helpers: [server/models/base.py](server/models/base.py)

## Seeding Process

Script: [server/utils/seed_database.py](server/utils/seed_database.py)
1. Loads breeds from [server/models/breeds.csv](server/models/breeds.csv) if empty.
2. Loads dogs from [server/models/dogs.csv](server/models/dogs.csv), assigns at least 3 per existing breed.
3. Randomizes adoption status and intake dates.

Run (from repo root):
```bash
python3 server/utils/seed_database.py
```

## API Endpoints

Defined in [server/app.py](server/app.py):
- GET `/api/dogs` → list (id, name, breed)
- GET `/api/dogs/<id>` → detailed dog info (404 if not found)
- GET `/api/breeds` → list breeds (id, name)

Response building uses SQLAlchemy query joins; serialization is manual (not using `Dog.to_dict()`).

## Front End Data Flow

- Client Svelte components fetch `/api/*` (e.g., [client/src/components/DogList.svelte](client/src/components/DogList.svelte), [client/src/components/DogDetails.svelte](client/src/components/DogDetails.svelte))
- Astro middleware proxies `/api/*` to Flask backend ([client/src/middleware.ts](client/src/middleware.ts))
- Environment override: `API_SERVER_URL` (defaults to `http://localhost:5100`)

## Development Workflow

### One-Command Full Stack (recommended)
From repo root:
```bash
./scripts/start-app.sh
```
This:
- Creates Python venv
- Installs backend deps from [server/requirements.txt](server/requirements.txt)
- Starts Flask on http://localhost:5100
- Installs Node deps (client)
- Starts Astro dev server on http://localhost:4321

PowerShell (Windows):
```powershell
./scripts/start-app.ps1
```

### Backend Only
```bash
cd server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

### Front End Only (expects API running)
```bash
cd client
npm install
npm run dev
```

### Seed + Run Clean
```bash
rm -f server/dogshelter.db
python3 server/utils/seed_database.py
python3 server/app.py
```

## Production / Build

### Client SSR Build
```bash
cd client
npm install
npm run build
```
Outputs server bundle under `client/dist/server/entry.mjs` (Node adapter).

### Client Docker Image
From `client/`:
```bash
docker build -t tailspin-client .
docker run -p 4321:4321 tailspin-client
```
(Flask API must be deployed separately; ensure `API_SERVER_URL` is set.)

### Environment Variables
- `API_SERVER_URL` (frontend proxy target)
- `FLASK_PORT` (used in scripts; defaults to 5100)
- `FLASK_DEBUG` (set in scripts for reload)

## Testing

### Python Unit Tests
File: [server/test_app.py](server/test_app.py)
Run:
```bash
python3 -m unittest discover server
```

### Playwright E2E
Config: [client/playwright.config.ts](client/playwright.config.ts)
Run (auto-start servers):
```bash
cd client
npm install
npx playwright install
npm run test:e2e
```

UI / debug variants:
```bash
npm run test:e2e:ui
npm run test:e2e:debug
```

### Combined Script (alternate)
From repo root:
```bash
client/run-tests.sh
```

## Important Files (Cross-Referenced)

- API: [server/app.py](server/app.py)
- Models init: [server/models/__init__.py](server/models/__init__.py)
- Dog model: [server/models/dog.py](server/models/dog.py)
- Breed model: [server/models/breed.py](server/models/breed.py)
- Seed script: [server/utils/seed_database.py](server/utils/seed_database.py)
- Front config: [client/astro.config.mjs](client/astro.config.mjs)
- Middleware: [client/src/middleware.ts](client/src/middleware.ts)
- E2E tests: [client/e2e-tests/](client/e2e-tests)
- Start script: [scripts/start-app.sh](scripts/start-app.sh)

## Known Quirks

- `Dog.to_dict()` in [server/models/dog.py](server/models/dog.py) references `self.breed`, but relationship backref name created in `Breed` is `breed_info`; current API code does not use `to_dict()`, so issue is masked.

## Quick Start (Fresh Clone)

```bash
# From repo root
./scripts/start-app.sh
# (Optional) Seed explicitly if DB empty
python3 server/utils/seed_database.py
# Visit:
# Frontend: http://localhost:4321
# API:      http://localhost:5100/api/dogs
```

## Summary

Backend serves structured dog + breed data via REST. Front end consumes via proxy middleware enabling consistent `/api/*` calls. SQLite keeps local state; CSV-driven seeding ensures repeatable demo content. Testing spans unit (mocked queries) and E2E (browser flows). Build path supports SSR Node deployment for the client, with independent deployment of the Flask API.