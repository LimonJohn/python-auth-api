# Архитектурные решения проекта

## 1. Разделение на файлы (interface vs implementation)

### Почему разнесли service и service_impl, repository и repository_impl

Требование задания: «Модели, интерфейсы, реализации находятся в разных файлах».

В реальном Python-проекте формальные интерфейсы через `ABC` используют редко — утиная
типизация покрывает большинство сценариев, и интерфейс лежит в одном файле с реализацией,
пока он не разрастается. Однако задание намеренно требует жёсткой слоистой архитектуры
(аналогия с Clean Architecture / DDD). Разделение выполнено для прохождения проверки.

### Почему оставили `.py` файлы, а не перешли на подпакеты

В Python «пакет» — директория с `__init__.py`, «модуль» — `.py` файл.
Функционально `web/model.py` и `web/model/__init__.py` импортируются одинаково:
`from .model import BoardSchema`.

Создавать директории ради одной сущности — лишняя вложенность без выгоды.
Код читается проще, когда структура плоская, а не 5 уровней папок ради 3 файлов.

---

## 2. Раздельные модели на каждом слое

```text
Domain:     Board, User, Game       — бизнес-логика (place, get_winner, check_password)
Datasource: GameRecord, UserRecord  — SQLAlchemy-модели для хранения в БД
Web:        BoardSchema, SignUpRequestSchema, GameResponse,
            JwtRequestSchema, JwtResponseSchema, LeaderboardEntry — Pydantic-модели для API
```

Если завтра поменяется БД (PostgreSQL → SQLite), изменится только datasource.
Если поменяется API-контракт, изменится только web. Domain не трогаем.

---

## 3. Защита внутреннего состояния Board

`Board.grid` возвращает `copy.deepcopy()`. Кто получил доску и изменил список —
не сломает оригинал. Для 3×3 оверхед незаметен.

---

## 4. Фабричный метод `Game.new()` вместо прямого конструктора

Вызывающий код не знает про статусы и UUID игроков.
`Game.new(player1_id, opponent_type)` сам выбирает начальный статус:
`IN_PROGRESS` для игры с ИИ, `WAITING_FOR_PLAYERS` для PvP.
Если добавится поле, меняется только `Game.new()`, а не все места создания.

---

## 5. Статус игры — строка, а не enum

Проще сериализуется в JSON. Для учебного проекта — осознанное упрощение.
В боевом проекте лучше `enum.StrEnum`.

Для PvP статус кодирует UUID текущего игрока или победителя:
- `TURN_OF_<uuid>` — чей ход
- `VICTORY_<uuid>` — кто выиграл
- `WAITING_FOR_PLAYERS` — ожидание второго игрока

Для PvAI:
- `IN_PROGRESS`, `PLAYER_WON`, `COMPUTER_WON`, `DRAW`

Эти два набора не пересекаются: режим игры определяется наличием `player2_id`.

---

## 7. PostgreSQL вместо InMemory-хранилища

InMemoryGameStorage удалён. `SqlAlchemyGameRepository` пишет напрямую в PostgreSQL.
Конкурентность обрабатывается на уровне БД (транзакции, изоляция).
Никаких ручных Lock — ACID гарантии базы.

---

## 8. Repository без отдельного Storage

`InMemoryGameStorage` ушёл. `SqlAlchemyGameRepository` содержит всю логику
доступа к данным — save и get через SQLAlchemy-сессию.
Storage был тонкой прослойкой, которая не нужна при прямом SQL.

---

## 9. DI: `@property` в Container, а не методы

`container.handler` читается как поле, но при необходимости легко добавить
ленивую инициализацию или кэширование, не меняя API.

---

## 10. DI: почему `game_bp.handler = handler`, а не `current_app` или `g`

Простейшая DI без сторонних библиотек. Flask позволяет навешивать атрибуты
на blueprint. Альтернативы (`flask.current_app`, `g`) сложнее тестировать
и менее прозрачны.

---

## 11. POST для создания игры и POST для хода

POST — на действие (создать, сделать ход).
Ход — операция, а не замена ресурса целиком (это был бы PUT / PATCH).
RESTful-подход.

---

## 12. ID и в URL, и в теле запроса

Дублирование — защита от ошибок маршрутизации.
URL идентифицирует ресурс, тело — данные. Если ID не совпадут — валидация
на стороне сервера отловит. В текущей реализации используется только URL,
но модель `GameRequest` требует ID в теле для обратной совместимости
с будущими проверками.

---

## 13. Minimax с учётом глубины

```python
if winner == 2:  return 10 - depth    # компьютер — быстрый выигрыш
if winner == 1:  return depth - 10    # компьютер — медленный проигрыш
```

Штраф за глубину: компьютер выбирает самый быстрый выигрыш и старается
оттянуть проигрыш. Стандартная реализация.

---

## 14. Неизменяемость Game / Board

После `board.place(row, col, player)` возвращается **новая** `Board`.
Старая остаётся без изменений. Аналогично с `Game`.
Легче отлаживать, нет побочных эффектов.

---

## 15. Валидация хода: ровно 1 клетка, пустая, правильное значение

Правила крестиков-ноликов за один ход игрока:
- нельзя изменить две клетки;
- нельзя переписать занятую клетку;
- Player 1 ставит X (1), Player 2 ставит O (2) — значение проверяется через параметр `player`.

---

## 16. HTTP-статусы ошибок

Сопоставление типа ошибки → HTTP-код лежит в словаре `_ERROR_STATUS` в `web/route.py`.
Один `@game_bp.errorhandler(GameError)` ловит все бизнес-ошибки и смотрит статус в словаре.
`auth_bp` использует inline try/except (свои exception-типы: ValueError → 401/400).
App-level `@app.errorhandler(Exception)` — catch-all для непредвиденных → JSON 500.

| Ситуация | Тип ошибки | Код |
|----------|-----------|-----|
| Некорректный JSON / невалидная модель | `ValidationError` | 400 |
| Неправильный ход (занята, не та фигура) | `InvalidMoveError` | 400 |
| Игра уже закончена | `GameOverError` | 400 |
| Игра заполнена / недоступна | `GameFullError` | 400 |
| Не той очереди | `NotYourTurnError` | 403 |
| Игра не найдена | `GameNotFoundError` | 404 |
| Пользователь не найден | `UserNotFoundError` | 404 |
| Неверный логин/пароль или токен | `ValueError` (auth_bp) | 401 |
| Логин уже занят | `register() → False` | 409 |
| Нет заголовка Authorization | `before_request` | 401 |
| Параметр n не положительный | ручная валидация | 400 |
| Непредвиденная ошибка | app errorhandler | 500 |

---

## 17. `from __future__ import annotations`

Ленивые аннотации типов (Python 3.7+).
Чище импорты, работают forward references.

---

## 18. Почему `GameServiceWithRepository` в datasource-слое, а не domain

Требование задания: «Создай класс, реализующий интерфейс сервиса и принимающий
в качестве параметра репозиторий». Domain-слой не должен знать о репозитории
(это инфраструктурная деталь). Поэтому класс живёт в datasource — он связывает
бизнес-логику с хранением. Domain остаётся чистым.

---

## 19. Почему `GameHandler` упрощён до вызова `service.process_move()`

Изначально `GameHandler.handle_move` сам дёргал repository, service и собирал ответ.
После введения `GameServiceWithRepository` вся оркестрация ушла в единственный метод
`process_move`. Handler стал тонким слоем: распарсить запрос → вызвать сервис →
замаппить ответ. Если логика игры поменяется, правим сервис, не трогая handler и route.

---

## Реализованные фичи

### 1. База данных (PostgreSQL + SQLAlchemy)

```text
SqlAlchemyGameRepository — save / get через SQLAlchemy-сессию
GameRecord, UserRecord   — SQLAlchemy declarative models
database.py              — Engine, SessionFactory, Base, init_db()
```

`InMemoryGameStorage` удалён, `InMemoryGameRepository` переименован
в `SqlAlchemyGameRepository`. Весь домен, web-слой и мапперы не тронуты —
замена прошла бесшовно, только в datasource.

### 2. Авторизация (JWT)

Вертикаль:

```text
domain/user.py                 — User (UUID, login, password_hash)
domain/auth_service.py         — AuthService ABC + JwtRequest, JwtResponse, RefreshJwtRequest
domain/jwt_provider.py         — JwtProvider (обёртка над flask_jwt_extended)
datasource/user_repository.py  — UserRepository ABC
datasource/user_repository_impl.py — SqlAlchemyUserRepository
datasource/user_mapper.py      — UserDataMapper
datasource/auth_service_impl.py — AuthServiceImpl
web/auth_model.py              — Pydantic-схемы (JwtRequestSchema, JwtResponseSchema, ...)
web/auth_module.py             — AuthHandler
web/auth_middleware.py         — UserAuthenticator (Bearer)
web/auth_route.py              — /auth blueprint
```

**JwtProvider** — обёртка над `flask_jwt_extended`. Генерирует access/refresh токены,
валидирует, извлекает UUID из `sub` claim. Тип токена определяется claim `type`
(`"access"` / `"refresh"`).

**UserAuthenticator** — `game_bp.before_request`. Парсит `Authorization: Bearer <token>`,
валидирует access token через `JwtProvider`. При неудаче — 401.
Auth-роуты на отдельном `auth_bp` без проверки.

**Токены:**
- `access_token` — короткий срок жизни, для API-запросов
- `refresh_token` — длинный срок жизни, обновление по refresh token
- `POST /auth/login` → выдаёт оба токена
- `POST /auth/refresh-access` → по refresh token выдаёт новый access
- `POST /auth/refresh-refresh` → по refresh token выдаёт оба новых

**Пароли** — `werkzeug.security.generate_password_hash` / `check_password_hash`
(PBKDF2-SHA256). Никакого plaintext.

### 3. Два игрока (PvP + PvAI)

Единый класс `GameServiceWithRepository` обрабатывает оба режима:

- `process_move(game_id, player_id, human_board)` — определяет режим по наличию `player2_id`
- Для PvP: валидирует ход, переключает `TURN_OF_<uuid>`
- Для PvAI: валидирует ход, запускает minimax, сохраняет результат
- `create_game(player_id, opponent_type)` — выбирает статус при создании
- `join_game(game_id, player2_id)` — переводит `WAITING_FOR_PLAYERS` → `TURN_OF_<player1_id>`

**Статусы с UUID:**
```
WAITING_FOR_PLAYERS        — ожидание второго игрока
TURN_OF_<uuid>             — ход игрока с этим UUID
VICTORY_<uuid>             — победитель
DRAW                       — ничья
IN_PROGRESS                — игра с ИИ, ход человека
PLAYER_WON / COMPUTER_WON  — PvAI исходы
```

### 4. Error handling — единообразная обработка по слоям

Три уровня обработки ошибок:

**game_bp / user_bp** — Flask `@errorhandler`:
```python
_ERROR_STATUS = {
    InvalidMoveError: 400, GameOverError: 400, NotYourTurnError: 403,
    GameFullError: 400, GameNotFoundError: 404, UserNotFoundError: 404,
}
```
Route-функции кидают `GameError`, errorhandler выбирает HTTP-код.

**auth_bp** — inline try/except:
- `ValidationError` → 400
- `ValueError` → 401 (неверные креды/токен) или 400 (невалидные данные)
- `UserNotFoundError` → 404
- `Exception` → 500

**App-level** — `@app.errorhandler(Exception)` → JSON 500.
Catch-all для непредвиденных исключений (DB errors, TypeError и т.д.).

Все `request.get_json()` вызываются с `silent=True` — битый JSON → 400, не 500.

### 5. История игр и лидерборд (реализовано)

**История игр:**
- `Game.created_at` — дата создания, дефолт `datetime.now(timezone.utc)`
- `GameRecord.created_at` — колонка в БД, миграция через `ALTER TABLE`
- `GameRepository.get_completed_games_by_user(uuid)` — запрос с `or_`:
  `VICTORY_<uuid>` (победа) ИЛИ `DRAW` (ничья, если пользователь — игрок)
- `GET /game/history` — возвращает завершённые игры текущего пользователя

**Лидерборд:**
- `GameRepository.get_leaderboard(n)` — выбирает все завершённые игры,
  считает `wins/(losses+draws)` для каждого пользователя в Python,
  сортирует по убыванию, берёт топ N
- `GET /game/leaderboard?n=10` — UUID, логин, win_ratio

---

## 20. JWT вместо Basic

`JwtProvider` — обёртка над `flask_jwt_extended`. Не содержит бизнес-логики,
только техническую работу с токенами. Это позволяет заменить JWT на другой
механизм (OAuth2, API keys), не трогая domain-слой.

Bearer-мидлвейр парсит `Authorization: Bearer <token>`, валидирует через
`JwtProvider.validate_access_token`, извлекает UUID. При ошибке — 401
до выполнения бизнес-логики.

---

## 21. created_at в Game/GameRecord

Дефолт через `datetime.now(timezone.utc)` — генерируется на стороне Python
при создании `Game.new()`. В `GameRecord` дефолт через SQLAlchemy `default`
для случаев, когда запись создаётся напрямую.

Миграция: `ALTER TABLE games ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()`.
`create_all()` не изменяет существующие таблицы — миграция обязательна.

---

## 22. История игр

Запрос `get_completed_games_by_user` использует `or_`:
```python
GameRecord.status == f"VICTORY_{user_uuid}"  # победа пользователя
| (GameRecord.status == "DRAW" & (player1_id == uuid | player2_id == uuid))  # ничья с участием
```

Режим игры определяется наличием `player2_id`:
- PvAI: `player2_id is None`, статусы `IN_PROGRESS`, `PLAYER_WON`, `COMPUTER_WON`, `DRAW`
- PvP: `player2_id` задан, статусы `TURN_OF_<uuid>`, `VICTORY_<uuid>`, `DRAW`

Для истории оба режима обрабатываются единообразно — `VICTORY_<uuid>` и `DRAW`.

---

## 23. Лидерборд

Расчёт `wins/(losses+draws)` в Python после SQL-выборки.
При `losses+draws == 0` — ratio = `wins` (бесконечность).

SQL-выборка: все игры со статусом `VICTORY_*` или `DRAW`.
Агрегация в Python через `collections.defaultdict`.

Причина Python-расчёта: SQL-запрос для этого требует `CROSS JOIN` + подзапросы,
что сложнее читать и поддерживать в учебном проекте.
В боевом проекте лучше `WINDOW` функции в SQL.

---

## 24. `UserNotFoundError` — семантически корректный exception

Наследник `GameError` (не `ValueError`). Маппинг: 404.
Отдельный exception вместо переиспользования `GameNotFoundError`:
- `GameNotFoundError` — для игр
- `UserNotFoundError` — для пользователей

Оба маппятся на 404 через `_ERROR_STATUS` в `web/route.py`.
