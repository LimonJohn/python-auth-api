# Бэкенд крестиков-ноликов с JWT-авторизацией и SQLAlchemy

[English version](README.md)

Python-бэкенд крестиков-ноликов: регистрация, вход, JWT access/refresh-токены, игровые эндпоинты и лидерборд, SQLAlchemy, PostgreSQL и слоистая архитектура.

## Обзор

- Flask-приложение.
- JWT access и refresh-токены.
- Репозитории на SQLAlchemy и PostgreSQL.
- Модели Pydantic и dependency injection.
- Blueprint'ы user, game и auth; игровые эндпоинты join, history и leaderboard.
- HOWTO с примерами curl.

## Результаты

- Регистрация и вход.
- Обновление access-токена и выдача refresh-токена.
- Слоистая структура: web, domain, datasource, DI.
- Документация в `src/docs/HOWTO.md`.

## Структура репозитория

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

## Быстрый старт

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/users_db
export JWT_SECRET_KEY=change-me
python -m src.main
```

## Ограничения

- Нужен PostgreSQL.
- Нужны `DATABASE_URL` и `JWT_SECRET_KEY`; без них приложение не запускается.
- Учебный проект, не продакшен-API.

## Документация

[`src/docs/HOWTO.md`](src/docs/HOWTO.md).

## Лицензия

MIT для оригинального кода API. См. [LICENSE](LICENSE) и [NOTICE](NOTICE).
