# HOWTO — Tic-Tac-Toe Backend

## Подготовка

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

createdb users_db

# Запуск приложения
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/users_db" JWT_SECRET_KEY="change-me" python -m src.main
```

## Авторизация (JWT)

```bash
# Регистрация
curl -X POST http://127.0.0.1:5000/auth/sign-up \
  -H "Content-Type: application/json" \
  -d '{"login": "alice", "password": "pass123"}'
# → {"success": true} 201

# Логин (возвращает JWT токены)
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login": "alice", "password": "pass123"}'
# → {"access_token": "...", "refresh_token": "...", "type": "Bearer"} 200

# Обновление accessToken
curl -X POST http://127.0.0.1:5000/auth/refresh-access \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
# → {"access_token": "...", "refresh_token": "...", "type": "Bearer"} 200

# Обновление refreshToken
curl -X POST http://127.0.0.1:5000/auth/refresh-refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
# → {"access_token": "...", "refresh_token": "...", "type": "Bearer"} 200

# Информация о пользователе
curl -X GET http://127.0.0.1:5000/auth/user-info \
  -H "Authorization: Bearer <access_token>"
# → {"id": "...", "login": "alice"} 200

# Неверный пароль
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login": "alice", "password": "wrong"}'
# → {"error": "Invalid login or password"} 401
```

## Игра против компьютера

```bash
AUTH="Authorization: Bearer <access_token>"

# Создать игру
GAME_ID=$(curl -s -X POST http://127.0.0.1:5000/game/ \
  -H "$AUTH" \
  -H "Content-Type: application/json" \
  -d '{"opponent": "computer"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')

# Сделать ход (крестик в верхний левый угол)
curl -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH" \
  -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[1,0,0],[0,0,0],[0,0,0]]}}"
# → { "board": { "cells": [[1,0,0],[0,2,0],[0,0,0]] }, "status": "IN_PROGRESS", ... }
```

## Игра с другим игроком

В двух разных терминалах (alice создаёт, bob присоединяется):

```bash
# Сначала получить токены для каждого игрока
TOKEN_A=$(curl -s -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login":"alice","password":"pass123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

TOKEN_B=$(curl -s -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login":"bob","password":"pass456"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

AUTH_A="Authorization: Bearer $TOKEN_A"
AUTH_B="Authorization: Bearer $TOKEN_B"

# Alice создаёт PvP-игру
GAME_ID=$(curl -s -X POST http://127.0.0.1:5000/game/ \
  -H "$AUTH_A" \
  -H "Content-Type: application/json" \
  -d '{"opponent": "user"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')

# Bob смотрит доступные игры
curl -X GET http://127.0.0.1:5000/game/available -H "$AUTH_B"

# Bob присоединяется
curl -X POST "http://127.0.0.1:5000/game/$GAME_ID/join" -H "$AUTH_B"

# Alice ходит (X)
curl -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_A" \
  -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[1,0,0],[0,0,0],[0,0,0]]}}"

# Bob ходит (O)
curl -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_B" \
  -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[1,2,0],[0,0,0],[0,0,0]]}}"

# Проверить состояние игры
curl -X GET "http://127.0.0.1:5000/game/$GAME_ID" -H "$AUTH_A"
```

## История игр

```bash
# Получить завершённые игры текущего пользователя
curl -X GET http://127.0.0.1:5000/game/history -H "$AUTH"
# → {"games": [{"id": "...", "status": "VICTORY_...", "created_at": "...", ...}]} 200
```

## Тестирование запроса истории по UUID

```bash
# Получить токены
TOKEN_A=$(curl -s -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login":"alice","password":"pass123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

TOKEN_B=$(curl -s -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login":"bob","password":"pass456"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

AUTH_A="Authorization: Bearer $TOKEN_A"
AUTH_B="Authorization: Bearer $TOKEN_B"

# ── Сценарий 1: победа против компьютера ──

GAME_ID=$(curl -s -X POST http://127.0.0.1:5000/game/ \
  -H "$AUTH_A" \
  -H "Content-Type: application/json" \
  -d '{"opponent": "computer"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')

# Выиграть: крестик по диагонали
curl -s -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_A" \
  -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[1,0,0],[0,1,0],[0,0,1]]}}"
# → status: "VICTORY_<alice_uuid>"

# Проверить историю — created_at должен присутствовать
curl -s -X GET http://127.0.0.1:5000/game/history -H "$AUTH_A" | python3 -m json.tool

# ── Сценарий 2: PvP, оба игрока в истории ──

GAME_ID=$(curl -s -X POST http://127.0.0.1:5000/game/ \
  -H "$AUTH_A" \
  -H "Content-Type: application/json" \
  -d '{"opponent": "user"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')

curl -s -X POST "http://127.0.0.1:5000/game/$GAME_ID/join" -H "$AUTH_B"

# Alice ходит (X) — центр
curl -s -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_A" -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[0,0,0],[0,1,0],[0,0,0]]}}"

# Bob ходит (O) — верхний левый
curl -s -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_B" -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[2,0,0],[0,1,0],[0,0,0]]}}"

# Alice добивает диагональ
curl -s -X POST "http://127.0.0.1:5000/game/$GAME_ID" \
  -H "$AUTH_A" -H "Content-Type: application/json" \
  -d "{\"id\": \"$GAME_ID\", \"board\": {\"cells\": [[2,0,0],[0,1,0],[0,0,1]]}}"
# → status: "VICTORY_<alice_uuid>"

# Alice видит победу
curl -s -X GET http://127.0.0.1:5000/game/history -H "$AUTH_A" | python3 -m json.tool

# Bob тоже видит эту игру (проигрыш, status = VICTORY_<alice_uuid>)
curl -s -X GET http://127.0.0.1:5000/game/history -H "$AUTH_B" | python3 -m json.tool
```

## Таблица лидеров

```bash
# Получить топ-10 лучших игроков
curl -X GET "http://127.0.0.1:5000/game/leaderboard?n=10" -H "$AUTH"
# → {"entries": [{"uuid": "...", "login": "alice", "win_ratio": 2.0}, ...]} 200

# Невалидный параметр n
curl -X GET "http://127.0.0.1:5000/game/leaderboard?n=abc" -H "$AUTH"
# → {"error": "Parameter 'n' must be a positive integer"} 400
```

## Информация о пользователе

```bash
# Получить информацию о пользователе по UUID
curl -X GET "http://127.0.0.1:5000/user/<user_uuid>" -H "$AUTH"
# → {"id": "...", "login": "alice"} 200
```

## HTTP-статусы ошибок

| Код | Когда |
|-----|-------|
| 201 | Успешное создание (игра, пользователь) |
| 200 | Успешный запрос |
| 400 | Невалидный JSON, неверный ход, игра закончена, игра недоступна, невалидный параметр |
| 401 | Нет Authorization header, неверный токен, неверные креды |
| 403 | Ход не того игрока |
| 404 | Игра или пользователь не найдены |
| 409 | Логин уже занят |
| 500 | Непредвиденная ошибка (JSON: {"error": "Internal server error"}) |
