# Backend API

Документация HTTP API учебного бэкенда (FastAPI).

## Общие сведения

- **Base URL**: `http://localhost:8000` (задаётся в `.env` через `BACKEND_HOST` и `BACKEND_PORT`).
- **Формат**: все запросы с телом и ответы — `application/json; charset=utf-8`.
- **Интерактивная документация FastAPI**: Swagger UI — `http://localhost:8000/docs`, ReDoc — `http://localhost:8000/redoc`, схема OpenAPI — `http://localhost:8000/openapi.json`.
- **Запуск сервера**: `cd backend && venv/bin/python src/main.py`. При старте создаются таблицы и накатывается сидер контента (`initial/migrations/*.sql`).

## Авторизация

Авторизация — по JWT, который сервер кладёт в cookie **`access_token`** при `signup` и `signin`.

- `POST` эндпоинты авторизации ставят `Set-Cookie: access_token=<jwt>` (`Max-Age`/`Expires` явно не выставлены — cookie живёт до закрытия сессии браузера, срок жизни самого JWT — 4320 минут / 72 часа).
- В запросах авторизованный клиент передаёт cookie `access_token` автоматически (в curl — через `-b` / `-c` cookie-jar).
- Cookie устанавливается с `Path=/`, `HttpOnly` и `SameSite=Lax`. Флаг `Secure` управляется переменной окружения `COOKIE_SECURE` (`1`, `true`, `yes` или `on` включают его; по умолчанию `false`). Для работы по HTTP значение должно быть `false`; для HTTPS рекомендуется `true`.
- Эндпоинты с пометкой **Auth: cookie** при отсутствии cookie, невалидном или истёкшем JWT возвращают `401 Unauthorized` с телом `{"detail": "Unauthorized"}`.
- `GET /api/public/profile` — исключение: работает без cookie и отвечает `200 OK` с `"authorized": false`.

## Формат ошибок и ограничения полей

Ошибки FastAPI возвращаются в виде:
```json
{"detail": "..."}
```
Для ошибок валидации схем (HTTP `422`) `detail` — массив объектов с полями `loc`, `msg`, `type`:
```json
{
  "detail": [
    {"type": "string_too_short", "loc": ["body", "password"], "msg": "String should have at least 5 characters", "input": "123"}
  ]
}
```

Ограничения pydantic-схем:

| Тип поля | Ограничения |
|---|---|
| `login` | строка 5–32 символа, пробелы по краям обрезаются |
| `password` / `confirm_password` | строка 5–32 символа, пробелы по краям сохраняются; в `signup` любой whitespace внутри пароля запрещён |
| `confirm_msg` | строка 1–16 символов |
| `age` | необязательное целое число от 1 до 99 (или `null`) |
| `lid` в `AnswerRequest` | целое число (`int`) |
| `lid` в `BuyLevelRequest` | целое число `> 0` (`gt=0`) |
| `answer` | строка 1–512 символов, пробелы по краям обрезаются |

## Механика уровней и очков (`exp_points`)

У каждого уровня есть `cost` (цена открытия/прохождения за очки) и `reward` (награда за самостоятельное решение).

- Статусы прогресса пользователя: `"locked"` (нет записи или ещё не открыт), `"unlocked"` (открыт, можно проходить), `"passed"` (пройден решением или покупкой).
- При регистрации автоматически открываются (`"unlocked"`) все уровни с `level_num = 1` во всех роадмапах.
- **Прохождение решением (`check_solution`)**: можно проходить только следующий доступный `unlocked` уровень. Ответ сначала проверяется базовым валидатором, затем классификатором. При верном ответе пользователь получает `reward` очков, уровень становится `passed`, а следующий `level_num` в этом роадмапе становится `unlocked`. Повторно пройти уже пройденный уровень нельзя (нельзя фармить очки).
- **Валидатор ответа перед классификатором**: ответ отклоняется (без обращения к модели и без побочных эффектов), если в нём **5 слов или меньше**, какое-то слово повторяется **более 3 раз** (без учёта регистра) или ответ совпадает с текстом самого вопроса. При отклонении возвращается `200 OK` с `{"correct_percentage": 0.0, "is_correct": false}`.
- **Покупка прохода (`buy_level`)**: можно купить только следующий непройденный `level_num`, имеющий статус `unlocked`. Списывается `cost` очков, уровень становится `passed` (reward за него не начисляется!), следующий `level_num` открывается.

---

## Публичные эндпоинты (`/api/public`)

Не требуют авторизации.

### `GET /api/public/roadmaps`

Список всех роадмапов.

**Ответ `200 OK`** — массив объектов:
```json
[
  {"rid": 1, "name": "базовые понятия", "difficulty": "beginners"},
  {"rid": 2, "name": "сетевые протоколы", "difficulty": "easy"}
]
```
Поля элемента: `rid` (int), `name` (str), `difficulty` (str).

---

### `GET /api/public/levels`

Карточки уровней конкретного роадмапа.

**Query-параметры**: `rid: int` (обязательный; отсутствие — `422`).

**Ответ `200 OK`** — массив `LevelCardSchema` (для несуществующего `rid` — пустой массив `[]`):
```json
[
  {"rid": 1, "lid": 1, "level_num": 1, "title": "Цифровая гигиена", "cost": 40, "reward": 50}
]
```

---

### `GET /api/public/show_map`

Карта всех роадмапов для рендеринга дерева/карты.

**Ответ `200 OK`** — объект, где ключи — идентификаторы роадмапов (строки в JSON), значения — `RoadmapPreviewSchema`. В уровнях preview **нет** полей `cost` и `reward`:
```json
{
  "1": {
    "name": "базовые понятия",
    "difficulty": "beginners",
    "levels": [
      {"lid": 1, "level_num": 1, "title": "Цифровая гигиена"},
      {"lid": 2, "level_num": 2, "title": "Личные данные"}
    ]
  }
}
```

---

### `GET /api/public/latest_article_cards`

Последние карточки статей (до 10 штук).

**Ответ `200 OK`**:
```json
[
  {"id": 1, "time_of_reading_minutes": 3, "title": "Пароли, фишинг и личные данные"}
]
```

---

### `GET /api/public/search_articles`

Поиск статей по подстроке в заголовке (`%query%`).

**Query-параметры**: `q: str` (обязательный; отсутствие — `422`).

**Ответ `200 OK`** — массив `ArticleCardSchema` (`id`, `time_of_reading_minutes`, `title`), либо `[]`.

---

### `GET /api/public/read_article`

Получение ссылки на HTML-статью.

**Query-параметры**: `id: int` (обязательный).

**Ответ `200 OK`** — `ArticleSchema`:
```json
{
  "id": 2,
  "time_of_reading_minutes": 3,
  "title": "Приватность и безопасность в сети",
  "presigned_url": "https://s3.../static-store/<key>?..."
}
```
`presigned_url` — временная ссылка в S3, действительна 3600 секунд (1 час). Ключ объекта детерминированно вычисляется из `title`.

**Ошибки**: `404` — статья не найдена.

---

### `GET /api/public/about`

Информация о проекте.

**Ответ `200 OK`**:
```json
{
  "developer": "Michael-JustAnotherDeveloper",
  "feedback": "https://github.com/Michael-JustAnotherDeveloper",
  "license": "MIT"
}
```

---

### `GET /api/public/profile`

Профиль текущего пользователя или флаг неавторизованного доступа.

**Ответ `200 OK`** — `UserProfileSchema`:

Авторизован:
```json
{"login": "alice", "exp_points": 150, "created_at": "2026-12-28T15:39:03", "authorized": true}
```
Не авторизован (нет cookie / cookie невалидна или истекла):
```json
{"login": null, "exp_points": null, "created_at": null, "authorized": false}
```

---

### `GET /api/public/rating`

Топ-50 пользователей по очкам опыта (по убыванию `exp_points`).

**Ответ `200 OK`**:
```json
[
  {"login": "alice", "exp_points": 250},
  {"login": "bob", "exp_points": 120}
]
```

---

## Аккаунт (`/api/account`)

### `POST /api/account/signup`

Регистрация нового пользователя.

**Тело запроса** (`SignUpRequest`):
```json
{"login": "newuser1", "password": "SecretPass1", "confirm_password": "SecretPass1", "age": 20}
```
`age` необязателен (можно опустить или передать `null`).

**Успех `201 Created`**:
- ставит cookie `access_token`;
- тело: `{"message": "success"}`.

**Ошибки**:
- `409 Conflict` — `"Confirm password mismatch"` (`password != confirm_password`) или `"user already exists"` (логин занят);
- `422` — в пароле есть пробелы/табы (`"whitespaces in password"`) или нарушены ограничения длины/возраста.

Побочный эффект: новому пользователю выставляется `exp_point = 0` и открываются (`unlocked`) все уровни с `level_num = 1`.

---

### `POST /api/account/signin`

Вход в существующий аккаунт.

**Тело запроса** (`SignInRequest`):
```json
{"login": "newuser1", "password": "SecretPass1"}
```

**Успех `200 OK`**:
- ставит cookie `access_token` (обновляет срок жизни);
- тело: `{"message": "success"}`.

**Ошибки**:
- `404` — пользователь с таким логином не найден;
- `401` — неверный пароль;
- `422` — некорректные типы/длина полей.

---

### `POST /api/account/logout`

Выход из аккаунта. Авторизация не обязательна.

**Успех `200 OK`**:
- удаляет cookie `access_token` через истёкший `Set-Cookie` с теми же флагами `Path`, `HttpOnly`, `SameSite` и `Secure`;
- тело: `{"message": "success"}`.

---

### `POST /api/account/delete_account`

Удаление аккаунта (авторизация через тело запроса, cookie не проверяется, но cookie в ответе удаляется).

**Тело запроса** (`DeleteAccountRequest`):
```json
{"login": "newuser1", "password": "SecretPass1", "confirm_msg": "banana"}
```
Для подтверждения в `confirm_msg` обязательно указывать `"banana"`.

**Успех `200 OK`** — `{"message": "success"}` и удаление cookie `access_token`.

**Ошибки**:
- `409 Conflict` — неверный `confirm_msg` (пустой detail);
- `404` — пользователь не найден;
- `401` — неверный пароль.

---

## Прогресс (`/api/progress`)

Все эндпоинты этой группы требуют **Auth: cookie `access_token`** (иначе `401`).

### `GET /api/progress/level`

Полные данные одного уровня.

**Query-параметры**: `lid: int` (обязательный).

**Ответ `200 OK`** — `LevelSchema` (`LevelCardSchema` + текст задания и описание/ссылка на материал):
```json
{
  "rid": 1,
  "lid": 1,
  "level_num": 1,
  "title": "Цифровая гигиена",
  "cost": 40,
  "reward": 50,
  "task": "Что такое цифровая гигиена и для чего она нужна?",
  "description": "Ответ должен объяснять..."
}
```
Примечание: endpoint возвращает содержимое уровня независимо от статуса прохождения пользователя (проверка статуса выполняется при `check_solution` и `buy_level`).

**Ошибки**: `401`, `404` (уровень с таким `lid` не найден), `422` (нет `lid`).

---

### `GET /api/progress/levels`

Список уровней пользователя с их статусами — для рендеринга карточек на фронтенде.

**Query-параметры**:
- `rid: int` (необязательный) — если передан, возвращает только уровни этого роадмапа; иначе — все уровни.

**Ответ `200 OK`** — массив `UserLevelStatusSchema`, отсортированный по `(rid, level_num)`:
```json
[
  {"rid": 1, "lid": 1, "level_num": 1, "title": "Цифровая гигиена", "cost": 40, "reward": 50, "beat_status": "passed"},
  {"rid": 1, "lid": 2, "level_num": 2, "title": "Личные данные", "cost": 80, "reward": 100, "beat_status": "unlocked"},
  {"rid": 1, "lid": 3, "level_num": 3, "title": "Надёжный пароль", "cost": 120, "reward": 150, "beat_status": "locked"}
]
```
Значения `beat_status` для фронтенда:
- `"passed"` — пройден;
- `"unlocked"` — открыт, можно решать или покупать;
- `"locked"` — ещё не открыт.

**Ошибки**: `401`.

---

### `POST /api/progress/check_solution`

Отправка ответа пользователя на проверку.

**Тело запроса** (`AnswerRequest`):
```json
{"lid": 1, "answer": "Цифровая гигиена — это набор привычек и правил безопасного использования устройств."}
```

**Успех `200 OK`** — `IsCorrectAnsSchema`:
```json
{"correct_percentage": 18.0, "is_correct": true}
```
или при неверном ответе / непрохождении валидатора:
```json
{"correct_percentage": 0.0, "is_correct": false}
```
Поле `correct_percentage` — процент уверенности классификатора (`int(confidence * 100)`; для ответов, отклонённых валидатором, всегда `0`).

Побочные эффекты при `"is_correct": true`:
- пользователю начисляется `reward` уровня в `exp_point`;
- текущий уровень получает статус `"passed"`, следующий `level_num` в этом роадмапе — `"unlocked"` (для последнего уровня роадмапа ничего дополнительного не открывается).

Побочные эффекты при `"is_correct": false` отсутствуют (баланс и статусы не меняются).

**Ошибки**:
- `401` — не авторизован;
- `404` — уровень `lid` не существует;
- `409 Conflict` — `"level is not available to pass"`: уровень не имеет статуса `unlocked` у этого пользователя или раньше него есть непройденный уровень (в т.ч. при повторной отправке уже пройденного уровня);
- `422` — отсутствует поле или `answer` вне диапазона 1–512 символов.

---

### `POST /api/progress/buy_level`

Покупка прохождения следующего доступного уровня за `exp_points` без получения `reward`.

**Тело запроса** (`BuyLevelRequest`):
```json
{"lid": 3}
```

**Успех `200 OK`** — `BuyLevelSchema`:
```json
{"lid": 3, "beat_status": "passed", "exp_points": 30}
```
`exp_points` — остаток очков на аккаунте после списания `cost`.

**Ошибки**:
- `401` — не авторизован;
- `402 Payment Required` — `"not enough exp_points"` (`exp_points < cost`, очки не списываются);
- `404` — уровень `lid` не существует;
- `409 Conflict` — `"only the next unlocked level can be bought"`: уровень уже пройден, не имеет статуса `unlocked` или до него остались непройденные уровни;
- `422` — `lid` отсутствует или `lid <= 0`.
