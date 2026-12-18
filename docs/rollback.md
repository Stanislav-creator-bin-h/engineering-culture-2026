# Відкат релізу

## Що сталось

Версія v0.1.1 без APP_ENV завершує запуск; зміна прийшла через PR #23.
Перевірка 2026-12-18T15:39:10.621619+00:00; обидва образи анонімно завантажено з GHCR.

## Як зрозуміли

Код завершення: 3. Лог:

```text
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Що зробили

```powershell
docker run --rm -p 127.0.0.1:8000:8000 ghcr.io/stanislav-creator-bin-h/engineering-culture-2026:v0.1.1
docker run --rm -p 127.0.0.1:8000:8000 ghcr.io/stanislav-creator-bin-h/engineering-culture-2026:v0.1.0
```

Після зупинки старого процесу /health повернув {"status": "ok", "version": "0.1.0"}.
Від виявлення падіння до /health відновленого контейнера: 2.282 с,
тобто 0.038 хв. Це локальне вимірювання, мережевий pull
виконано перед початком таймера. Процес: uid=1000(app) gid=1000(app) groups=1000(app).

## Що далі

Для v0.1.1 додати -e APP_ENV=production; перевірено /health:
{"status": "ok", "version": "0.1.1"}. Старі теги не перепризначати.

## Що зробили б інакше

Перевіряти запуск без конфігурації до тегування; несумісні зміни оточення
позначати в release notes. Коміт документа створити після публікації v0.1.1.
