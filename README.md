# Job Application Tracker API

A REST API built with **FastAPI**, **SQLAlchemy 2.0**, and **PostgreSQL** to track co-op and internship applications, filter/search/paginate entries, view application status stats, and isolate user data via JWT authentication. I have only used python to build this project. It is an interesting project to learn backend coding and how the code works.

## Tech Stack
- **Framework:** FastAPI + Uvicorn
- **Database & ORM:** PostgreSQL 16, SQLAlchemy 2.0, `psycopg2-binary`
- **Validation & Auth:** Pydantic v2, PyJWT, `bcrypt`
- **Testing & Tooling:** `pytest`, `httpx`, Docker / Docker Compose, GitHub Actions, Render

## Project Structure
- `app/main.py`: App entrypoint, lifespan table creation, router registration, and `/health` endpoint
- `app/config.py` & `app/database.py`: Settings, engine/URL normalization, session management, and `get_db`
- `app/security.py` & `app/deps.py`: Password hashing/verification, JWT creation/decoding, and `get_current_user`
- `app/models.py` & `app/schemas.py`: SQLAlchemy ORM models and Pydantic request/response schemas
- `app/routers/auth.py`: `POST /auth/register` and `POST /auth/login`
- `app/routers/applications.py`: CRUD endpoints, filtering/search/pagination, ownership checks, and `/applications/stats/summary`
- `tests/`: Automated test suite (`pytest`) using an in-memory SQLite override

## Running Locally
1. Create and activate a virtual environment, then install dependencies:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt