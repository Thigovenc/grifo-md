# Full Stack FastAPI Template, inside

The Full Stack FastAPI Template is a starting point for web applications: a FastAPI backend with PostgreSQL and a React dashboard, with JWT login, sign-up, password recovery by email, user administration and a sample CRUD ("items") already in place. Since July 2026, FastAPI itself serves the built frontend, so production has a single web service plus the database. The default deployment is FastAPI Cloud through GitHub Actions, with Docker Compose and Traefik as the self-hosted alternative. The point that most deserves attention is the committed `.env` file, which holds default `changethis` passwords: the backend refuses to start with them outside development mode, but they must be changed before publishing.

> Explored on December 30, 2026, at commit `7578e89` (December 21, 2026) of [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template). Sources: the repository's code and documentation.

## Context

- **For whom:** teams that want to start a web product without building authentication, database, dashboard and deployment from scratch. ([README.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/README.md))
- **How it is used:** with GitHub's "Use this template" button, which creates a new repository from this one. (`README.md`)
- **What comes ready:** login, sign-up, password change and recovery, a user administration dashboard, an items CRUD, dark mode, emails built with React Email and end-to-end tests with Playwright. (`README.md`)
- **Out of scope:** business rules. The "items" CRUD exists to be replaced by each project's own domain. (inferred: the `Item` model only has a title and a description, in `backend/app/models.py`)
- **License:** MIT. (`LICENSE`)

## Overview

The browser talks to a single service, the backend, which serves both the API under `/api/v1` and the dashboard pages. The backend writes to PostgreSQL and sends emails over SMTP. When self-hosted, Traefik sits in front, terminates HTTPS and forwards to the backend and to Adminer.

```mermaid
flowchart LR
  N[Browser] -->|HTTPS| T[Traefik]
  T --> B[FastAPI backend<br/>API + React dashboard]
  T --> A[Adminer]
  B --> P[(PostgreSQL)]
  A --> P
  B -->|SMTP| E[Email server]
  B -.->|errors| S[Sentry]
```

## Components

### Application

- **Backend (FastAPI, Python 3.14):** exposes the API under `/api/v1` and serves the built frontend at the root `/`. It runs with `fastapi run --workers 4`. (`backend/app/main.py`, `backend/Dockerfile`)
- **Dashboard (React, TypeScript, Vite):** uses TanStack Router and TanStack Query, Tailwind CSS and shadcn/ui. It keeps the access token in `localStorage` and, on every 401 or 403 response, deletes the token and goes back to `/login`. (`frontend/src/main.tsx`)
- **Generated API client:** the `generate-client` command uses `openapi-ts` to generate the TypeScript client from the backend's OpenAPI. That is why every route gets a unique id in the form `<tag>-<name>`. (`frontend/package.json`, `backend/app/main.py`)
- **Email templates (React Email):** they live in `packages/react-email` and are exported as HTML to `backend/app/email-templates`. (`packages/react-email/package.json`)

### Data and supporting services

- **PostgreSQL 18:** the application database, accessed through SQLModel (on top of SQLAlchemy) with the `psycopg` driver. Tables are created by Alembic migrations, not by the code. (`compose.yml`, `backend/app/core/config.py`, `backend/app/core/db.py`)
- **Adminer:** a web interface to inspect the database, published on the `adminer.` subdomain. (`compose.yml`)
- **Mailpit (development only):** catches the emails sent, instead of delivering them, and shows them at `localhost:8025`. (`compose.override.yml`, `development.md`)
- **Sentry (optional):** receives errors when `SENTRY_DSN` is set and the environment is not development. (`backend/app/main.py`)

### Infrastructure

- **Traefik 3.7:** a reverse proxy that reads container labels in Docker. In self-hosted deployments it redirects HTTP to HTTPS and gets certificates from Let's Encrypt. (`compose.yml`, `compose.deploy.yml`)
- **GitHub Actions:** backend tests, Docker Compose tests, Playwright, pre-commit and deployment. (`.github/workflows/`)
- **FastAPI Cloud:** the default deployment target, with the database on Neon or Supabase. ([deployment.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/deployment.md))

## API routes

All of them sit under `/api/v1`. The `private` routes only exist when `FASTAPI_ENV` is `development`. (`backend/app/api/main.py`)

| Group | Routes | Who may call |
|---|---|---|
| Login | `POST /login/access-token`, `POST /login/test-token`, `POST /password-recovery/{email}`, `POST /reset-password/` | public, except `test-token` |
| Users | `GET`, `POST /users/`; `GET`, `PATCH`, `DELETE /users/me`; `PATCH /users/me/password`; `POST /users/signup`; `GET`, `PATCH`, `DELETE /users/{user_id}` | list, create, change and delete others: superuser only; `signup`: public |
| Items | `GET`, `POST /items/`; `GET`, `PUT`, `DELETE /items/{id}` | the item's owner, or a superuser |
| Utilities | `GET /utils/health-check/`, `POST /utils/test-email/` | public; the test email is superuser only |
| Private | `POST /private/users/` | anyone, without login, but it only exists in development |

(`backend/app/api/routes/`)

## Flows

### Logging in to the dashboard

1. The dashboard sends email and password to the backend at `POST /api/v1/login/access-token`, as an OAuth2 form. (`backend/app/api/routes/login.py`)
2. The backend looks up the user in PostgreSQL by email. (`backend/app/crud.py`)
3. The backend checks the password with Argon2, also accepting old bcrypt hashes. If the hash is in an old format, it saves the new version. When the email does not exist, it runs the same check against a dummy hash, so the response takes the same time and does not reveal which emails exist. (`backend/app/crud.py`, `backend/app/core/security.py`)
4. The backend returns a JWT to the dashboard, signed with `SECRET_KEY` (HS256) and valid for 8 days. (`backend/app/core/config.py`, `backend/app/core/security.py`)
5. The dashboard stores the token in `localStorage` and sends it with every following call. (`frontend/src/main.tsx`)
6. On each protected route, the backend decodes the token, loads the user from the database and rejects inactive users. (`backend/app/api/deps.py`)

### Creating an item

1. The dashboard sends title and description to the backend at `POST /api/v1/items/`, with the token. (`backend/app/api/routes/items.py`)
2. The backend identifies the user from the token and sets them as the item's owner. (`backend/app/api/routes/items.py`)
3. The backend writes the item to PostgreSQL and returns the created item to the dashboard. (`backend/app/api/routes/items.py`)

Users who are not superusers only list and change their own items. When a user is deleted, their items are deleted with them, in cascade. (`backend/app/models.py`)

### Recovering a password

1. The dashboard asks the backend for recovery at `POST /api/v1/password-recovery/{email}`. (`backend/app/api/routes/login.py`)
2. If the email exists, the backend creates a reset token and sends the link over SMTP. The token is a JWT holding the email, signed with `SECRET_KEY` and valid for 48 hours. The response is always the same, whether the email exists or not. (`backend/app/api/routes/login.py`, `backend/app/utils.py`)
3. The person opens the link and the dashboard sends the token and the new password to the backend at `POST /api/v1/reset-password/`. (`backend/app/api/routes/login.py`)

### Publishing to FastAPI Cloud

1. A push to the `master` branch triggers the `deploy.yml` workflow in GitHub Actions. (`deployment.md`)
2. The workflow builds the frontend into `backend/app/frontend`. (`.github/workflows/deploy.yml`)
3. The workflow runs `scripts/prestart.sh`, which applies the Alembic migrations to PostgreSQL and creates the first superuser. (`backend/scripts/prestart.sh`)
4. The workflow publishes with `fastapi deploy`. (`.github/workflows/deploy.yml`)

## Data

There are two tables: `user` and `item`. Each item has an owner, and ids are UUIDs. Real excerpt from `backend/app/models.py`:

```python
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    items: list[Item] = Relationship(back_populates="owner", cascade_delete=True)

class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
```

- **user:** unique email, name, hashed password, `is_active`, `is_superuser` and creation date.
- **item:** title (up to 255 characters), optional description, owner and creation date.
- **Migrations:** 6 files in `backend/app/alembic/versions/`, for example the switch from integer ids to UUIDs and cascade deletion. (`backend/app/alembic/versions/`)

## Running and configuring

For development, the database and Mailpit run in Docker, and the backend and Vite run directly on the machine (`development.md`):

```bash
docker compose up -d db mailpit
cd backend && uv sync && uv run bash scripts/prestart.sh && uv run fastapi dev
# in another terminal, at the root
bun install && bun run dev
```

Local addresses: dashboard at `localhost:5173`, API at `localhost:8000`, interactive docs at `localhost:8000/docs` and Mailpit at `localhost:8025`. You can also start everything with `docker compose watch`. (`development.md`)

Excerpt from `compose.yml`, with the backend waiting for the database to be healthy:

```yaml
services:
  db:
    image: postgres:18
  adminer:
    image: adminer
    depends_on:
      - db
  backend:
    image: backend:latest
    depends_on:
      db:
        condition: service_healthy
```

Required variables (names only): `PROJECT_NAME`, `SECRET_KEY`, `FIRST_SUPERUSER`, `FIRST_SUPERUSER_PASSWORD` and `DATABASE_URL`. The email ones (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAILS_FROM_EMAIL`) and `SENTRY_DSN` are optional. Sending email only works with `SMTP_HOST` and `EMAILS_FROM_EMAIL` set. (`backend/app/core/config.py`, `deployment.md`)

## Architecture decisions

| Decision | Why | Trade-off |
|---|---|---|
| FastAPI serves the built frontend | One service and one domain, no CORS in production (`README.md`, `backend/app/main.py`) | Every frontend change needs a new build and a new backend deploy |
| JWT in `localStorage` | Simple, no server-side session (`frontend/src/main.tsx`) | A script injected into the page can read the token (inferred: the known risk of `localStorage`) |
| 8-day access token, no refresh token | Fewer trips to the login page (`backend/app/core/config.py`) | A leaked token is valid for up to 8 days (inferred: there is no revocation route among the routes listed) |
| Argon2, with bcrypt accepted and migrated at login | Old passwords keep working and are upgraded gradually (`backend/app/core/security.py`, `backend/app/crud.py`) | Two hashing libraries to maintain |
| Tables only through Alembic migrations | A versioned history of database changes (`backend/app/core/db.py`) | `prestart.sh` must run before every deploy |

## What is changing

- Over six months, the most-changed files are the release notes, the dependency files (`uv.lock`, `bun.lock`), `compose.yml` and the workflows. So recent work is maintenance and deployment, not new features. (git history)
- The latest behavior change fixes intermittent 502 errors when Traefik reuses idle connections: the backend now keeps connections open for 100 seconds, above Traefik's 90. (commit of December 22, 2026; `FASTAPI_TIMEOUT_KEEP_ALIVE` in `compose.yml`)
- In August 2026, CORS was simplified and development mode came to be set by `FASTAPI_ENV`. In July, the frontend started being served by FastAPI. (history of `backend/app/main.py`)

## Risks

- **Committed default passwords:** the repository's `.env` holds three `changethis` values. The backend raises an error with them outside development, but with `FASTAPI_ENV=development` it only warns. (`.env`, `backend/app/core/config.py`)
- **Private route without login:** `POST /private/users/` creates users without requiring a token and is active whenever `FASTAPI_ENV` is `development`. A published environment with that value would let anyone create accounts. (`backend/app/api/main.py`, `backend/app/api/routes/private.py`)
- **Reusable reset link:** the reset token keeps no state, so the same link works until it expires, even after being used. (inferred: `verify_password_reset_token` only checks signature and expiry, in `backend/app/utils.py`)
- **No login attempt limit:** no route or middleware in the backend limits attempts. (searched for "rate" and "limit" in the Python code; Traefik could be set up for this, but it is not in the files read)
- **Database reachable from CI:** deployment runs migrations from GitHub Actions, so PostgreSQL must accept connections from GitHub's runners. (`deployment.md`)
- **Adminer published:** in the Docker Compose deployment, Adminer sits on a public subdomain, protected only by the database password. (`compose.deploy.yml`; no extra authentication in the labels read)

## Open questions

- Do teams using the template usually add login attempt limits and token revocation? The documentation does not cover it. The repository's issues are worth a look.
- Does FastAPI Cloud apply request limits on its own? It is not in the repository's documentation; see the FastAPI Cloud docs.
- What is the test coverage? There are 21 test files, Pytest and Playwright, and a coverage workflow, but the number does not appear in the repository. (`.github/workflows/coverage-status.yml`)

## Glossary

- **JWT:** a signed token that proves who the user is, sent with every call.
- **SQLModel:** a library that combines database models (SQLAlchemy) and validation models (Pydantic) in the same class.
- **Alembic:** a database migration tool for Python.
- **Superuser:** an account allowed to manage other users and see all items.
- **Traefik:** a reverse proxy that discovers services through Docker labels.

## Sources

1. Repository [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template), commit `7578e89`, consulted on December 30, 2026.
2. [README.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/README.md): technologies and features.
3. [development.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/development.md): local environment, Compose and `.env`.
4. [deployment.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/deployment.md): publishing to FastAPI Cloud and variables.
5. Code read: `backend/app/main.py`, `backend/app/api/main.py`, `backend/app/api/deps.py`, `backend/app/api/routes/login.py`, `backend/app/api/routes/items.py`, `backend/app/api/routes/users.py`, `backend/app/models.py`, `backend/app/crud.py`, `backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/core/db.py`, `backend/app/utils.py`, `backend/app/api/routes/utils.py`, `backend/app/api/routes/private.py`, `backend/Dockerfile`, `backend/scripts/prestart.sh`, `frontend/src/main.tsx`.
6. Infrastructure read: `compose.yml`, `compose.override.yml`, `compose.deploy.yml`, `.github/workflows/deploy.yml`.
7. Git history: `git log` for the last 6 months and for `backend/app/main.py`.
