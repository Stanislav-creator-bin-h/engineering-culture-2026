# Бюро знахідок

[![CI](https://github.com/Stanislav-creator-bin-h/engineering-culture-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/Stanislav-creator-bin-h/engineering-culture-2026/actions/workflows/ci.yml)

## Призначення

FastAPI-сервіс для навчального обліку знайдених речей. Дозволяє створювати,
шукати, фільтрувати, сортувати, оновлювати й видаляти знахідки.
Дані живуть у пам'яті одного процесу і зникають після його перезапуску.
Використовуйте вигадані дані; автентифікації власників записів немає.

## Вимоги

Python 3.12+, Git; GNU Make для `make` (Linux, WSL або Codespaces).
Docker Desktop / Engine потрібен для `make build` та запуску релізних образів.
У PowerShell доступні еквівалентні команди Python нижче.

## Запуск

```powershell
git clone https://github.com/Stanislav-creator-bin-h/engineering-culture-2026.git
Set-Location engineering-culture-2026
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env
$env:APP_ENV = 'local'
.\.venv\Scripts\python.exe -m app
```

Linux/WSL: `make install`, скопіювати `.env.example` у `.env`, задати
`APP_ENV=local` у `.env`, виконати `make run`.
У другому терміналі: `curl.exe -fsS http://127.0.0.1:8000/health`.
Очікується HTTP 200 та JSON з `status: ok` і номером версії.

Запуск стабільного релізу без клонування:

```powershell
docker run --rm -p 127.0.0.1:8000:8000 ghcr.io/stanislav-creator-bin-h/engineering-culture-2026:v0.1.0
```

Для v0.1.1 потрібне явне `-e APP_ENV=production`; без нього запуск навмисно
завершується. `make build` збирає поточний код, а релізний тег є незмінним.

### HTTP API

- `GET /health` — живість і версія.
- `GET /items?status=new&q=текст&sort=-created_at&limit=20&offset=0` — список.
- `POST /items` — створення (201).
- `GET /items/{id}`, `PATCH /items/{id}`, `DELETE /items/{id}` — робота з записом.
- `GET /metrics` — лічильники запитів/5xx, коди відповідей та серверний p95.
- `GET /reports/summary`, `GET /reports/export.csv` — звіти за записами.
- `GET /summary` — текстове зведення з заголовком `X-Internal-Key`.

Фільтрація і пошук виконуються перед сортуванням та пагінацією.
`limit` за замовчуванням 20, понад 100 обрізається до 100; `limit=0` дає `[]`.
`offset` за замовчуванням 0; `X-Total-Count` рахується до вибору сторінки.
Від'ємні та нецілі параметри дають 422; порожній результат дає `[]`.
Пошук за `title` ігнорує регістр; сортування лише `created_at` / `-created_at`.
PATCH змінює лише передані поля; явний null дає 422. Невідомий id дає 404.
Видалення дає 204 без тіла; повторне видалення дає 404.
`title`: 1–200 символів, `description`: до 2000 символів.

### Формат помилок

Некоректний запит повертає 422. Поле `errors` містить список об'єктів
`field` (назва поля) і `reason` (порада українською). Наприклад:
`{"errors":[{"field":"title","reason":"Введіть непорожній текст."}]}`.
Сумісне поле `detail` залишається для попередніх клієнтів; наявні тести не послаблено.
Значення запиту й об'єкти винятків не повертаються у відповіді валідації.
Невідомий id повертає 404 із `detail`. `X-Request-ID` дозволяє знайти запит у логах.

## Конфігурація

`.env` не комітиться; `.env.example` містить лише назви без секретів.

| Змінна | Призначення | Типове значення |
| --- | --- | --- |
| APP_NAME | Назва сервісу | Starter Service |
| APP_ENV | Оточення; потрібне для запуску | немає, задати local / production |
| APP_HOST | Адреса bind | 127.0.0.1; в образі 0.0.0.0 |
| APP_PORT | Порт | 8000 |
| APP_LOG_LEVEL | Рівень uvicorn | info |
| APP_RELOAD | Перезавантаження для розробки | 0 |
| INTERNAL_API_KEY | Ключ службового зведення | немає; /summary дає 503 |

Новий ключ створюйте локально через `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
Значення не переносіть у команди PR або документацію. Неправильний ключ дає 401.

## Тести

`make lint` перевіряє Ruff format/check, `make test` запускає pytest.
Очікується нульовий код виходу, без failed / error. PowerShell:

```powershell
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest
```

## Документація

- [Файли документації](docs/index.md) у [docs/](docs/).
- [Сайт GitHub Pages](https://stanislav-creator-bin-h.github.io/engineering-culture-2026/).
- [Runbook](docs/runbook.md), [відкат](docs/rollback.md), [безпека](docs/security.md).
- [Робоча угода](CONTRIBUTING.md), [історія релізів](CHANGELOG.md).
