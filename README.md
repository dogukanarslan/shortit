# Shortit

A simple URL shortener built with Django and Django REST Framework, backed by PostgreSQL.

## Running locally

```bash
cp .env.example .env
docker compose up --build
```

The app will be available at http://localhost:8000. Migrations run automatically on startup.

## Local development

Requires a local PostgreSQL instance. Start it, create the database/user, and point `.env` at it (note `POSTGRES_HOST=localhost` rather than `db`):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/links/` | Create a short link with `{"url": "https://example.com"}` (public) |
| `GET` | `/api/links/mine/` | List your short links (requires token) |
| `POST` | `/api/auth/register/` | Create an account with `username`, `password`, `email` |
| `POST` | `/api/auth/login/` | Get an auth token with `username`, `password` |
| `GET` | `/<code>/` | Redirect to the original URL |

Pass the login token as `Authorization: Token <key>` to associate created links with your account or list your links.
