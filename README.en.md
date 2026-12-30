# FastAPI API 

![Work in progress](https://img.shields.io/badge/status-Work_In_Progress-orange)



[![Português](https://img.shields.io/badge/idioma-Portugu%C3%AAs-green)](README.md)
[![English](https://img.shields.io/badge/language-English-blue)](#)

REST API built with **FastAPI**, **Python 3.12**, **Gunicorn/Uvicorn**, and **SQLite** (via async SQLAlchemy), containerized with Docker.

## Stack

- **Python** 3.12 (`python:3.12-slim`)
- **FastAPI** + **Gunicorn** (2 `uvicorn.workers.UvicornWorker` workers)
- **Pydantic Settings** for environment variable configuration
- **SQLite** (initialized via `criar_tabelas.py`)
- **Docker** (non-root `appuser` and `entrypoint.sh`)

## Expected structure

```text
.
├── core/
│   └── configs.py
├── criar_tabelas.py
├── main.py
├── requirements.txt
├── entrypoint.sh
├── Dockerfile
├── .dockerignore
└── .env              # untracked and ignored during Docker build
```

## Configuration (`.env`)

The application requires the environment variables below (validated by Pydantic Settings on startup). Create a `.env` file at the project root (do not commit it to Git):

```env
DB_URL=sqlite+aiosqlite:///./app.db
JWT_SECRET=replace-with-a-strong-secret
```

> **Note:** make sure `.env` is listed in both `.gitignore` and `.dockerignore` so secrets are never baked into image layers.

## Running with Docker

### 1. Build the image

```powershell
docker build -t fastapi:dev .
```

### 2. Start the container (recommended — detached mode)

```powershell
docker run -d --name fastapi-local -p 8000:8000 --env-file .env fastapi:dev
```

*(The `entrypoint.sh` script automatically runs `python criar_tabelas.py` before starting Gunicorn.)*

To run without a `.env` file, pass the variables directly:

```powershell
docker run -d --name fastapi-local -p 8000:8000 `
  -e DB_URL="sqlite+aiosqlite:///./app.db" `
  -e JWT_SECRET="replace-with-a-strong-secret" `
  fastapi:dev
```

### 3. Verify the API is running

- **Docs (Swagger):** `http://localhost:8000/docs`
- **Container status:** `docker container ls`
- **Live logs:** `docker logs -f fastapi-local`

## Useful commands

| Action | Command |
| --- | --- |
| List running containers | `docker container ls` |
| List all containers (including stopped) | `docker container ls -a` |
| View logs | `docker logs fastapi-local` |
| Open a shell inside the container | `docker exec -it fastapi-local /bin/sh` |
| Run `criar_tabelas.py` manually | `docker exec -it fastapi-local python criar_tabelas.py` |
| Stop the container | `docker stop fastapi-local` |
| Remove the container (before recreating with the same name) | `docker rm -f fastapi-local` |
| Run in foreground and remove on exit | `docker run --rm -p 8000:8000 --env-file .env fastapi:dev` |

## Important notes

- **Line endings in `entrypoint.sh`:** always save with **LF (`\n`)**. On Windows, CRLF (`\r\n`) can prevent the script from running inside Linux.
- **Database reset on boot:** if `criar_tabelas.py` calls `drop_all`, every container recreation will wipe and recreate all tables. Before using volumes or deploying to production, remove the unconditional `drop_all` (keep only `create_all` or guard it behind an environment flag).
- **Persistence:** SQLite currently lives in the container's ephemeral filesystem. For true persistence across recreations, remove `drop_all` and configure a named volume or migrate to PostgreSQL via `docker-compose.yml`.
