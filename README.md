# Tic-Tac-Toe backend with JWT auth and SQLAlchemy

[Русская версия](README.ru.md)

Python backend for Tic-Tac-Toe with user registration, login, JWT access and refresh tokens, game and leaderboard endpoints, SQLAlchemy, PostgreSQL and layered architecture.

## Overview

- Flask application.
- JWT access and refresh tokens.
- SQLAlchemy and PostgreSQL repositories.
- Pydantic models and dependency injection.
- User, game and auth blueprints; game endpoints include join, history and leaderboard.
- HOWTO with curl examples.

## Results

- Registration and login.
- Access token refresh and refresh token issuance.
- Layered structure: web, domain, datasource, DI.
- Documentation in `src/docs/HOWTO.md`.

## Repository layout

```text
.
├── LICENSE
├── NOTICE
├── requirements.txt
└── src
    ├── main.py
    ├── datasource
    ├── di
    ├── domain
    ├── web
    └── docs
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/users_db
export JWT_SECRET_KEY=change-me
python -m src.main
```

## Limitations

- Requires PostgreSQL.
- `DATABASE_URL` and `JWT_SECRET_KEY` are required; the app exits without them.
- Lab project, not production API.

## Documentation

[`src/docs/HOWTO.md`](src/docs/HOWTO.md).

## License

MIT for the original API code. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
