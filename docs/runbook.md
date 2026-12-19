---
layout: default
---
# Runbook

## Як запустити

```powershell
$env:APP_ENV = 'local'
.\.venv\Scripts\python.exe -m app
```

Linux/WSL: `APP_ENV=local make run`.

## Як перевірити, що сервіс живий

`curl.exe -fsS http://127.0.0.1:8000/health` — 200, status ok.

## Де логи

JSON у stderr: ts, level, event, request_id, method, path, status, duration_ms.
`python tools/healthcheck.py http://127.0.0.1:8000` — код 0.
`curl.exe -fsS http://127.0.0.1:8000/metrics` — requests_total, errors_total, status_codes, duration_ms_p95.
stdout/stderr процесу. Для контейнера: `docker logs --tail 100 lost-found`.
Логи не комітити; локально перенаправляти обидва потоки в service.log.

## Як відкотити реліз

[Повний порядок і докази](rollback.md).

```powershell
docker run --rm -p 127.0.0.1:8000:8000 ghcr.io/stanislav-creator-bin-h/engineering-culture-2026:v0.1.0
```

Спочатку зупинити попередній процес, який займає порт 8000.
