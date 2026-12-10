# MHN Appointment System (IT 120 Final Project)

A small web-based appointment system packaged with Docker. Users can book, view, edit and delete appointments.
It runs as two containers with Docker Compose: a Flask web app and a PostgreSQL database.

**Software Design Pattern:** Repository Pattern (see `app/repository.py`).

## Technologies
Python 3.12, Flask, Gunicorn, PostgreSQL 16, Docker, Docker Compose.

## Prerequisites
- Docker Desktop (includes Docker Compose v2). Check with `docker --version` and `docker compose version`.
- Git (to clone the repository).

## Run it
```bash
git clone <your-repository-url>
cd appointment-system
cp .env.example .env          # on Windows: copy .env.example .env
# edit .env and set your own POSTGRES_PASSWORD
docker compose up --build -d
```
Open http://localhost:8000 in your browser. Health check: http://localhost:8000/health

## Useful commands
| Purpose | Command |
|---|---|
| Show running services | `docker compose ps` |
| View logs | `docker compose logs` or `docker logs appointment_web` |
| Inspect a container | `docker inspect appointment_web` |
| Stop / start one container | `docker stop appointment_web` / `docker start appointment_web` |
| Stop and remove the containers (data is kept) | `docker compose down` |
| Remove containers and the data volume | `docker compose down -v` |
| Run the unit tests | `pip install -r requirements.txt pytest` then `python -m pytest tests` |

## Configuration (environment variables)
Set in `.env` (never commit it): `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DB_HOST`, `DB_PORT`, `REPO_BACKEND` (`postgres` or `memory`), `WEB_PORT`.

## Data persistence
The database files are stored in the named volume `pgdata`. Appointments stay after `docker compose down` and come back after `docker compose up`.

## Project structure
```
app/            Flask app (app.py), service.py, repository.py, models.py, templates, static
tests/          Unit tests using the in-memory repository
Dockerfile      Image for the web app
docker-compose.yml   web + db services, port mapping, volume, environment variables
scripts/        Windows .bat helpers used for the demo
```
