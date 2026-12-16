FROM python:3.12-slim

WORKDIR /app

# Конфігурація надходить з оточення. APP_ENV не зашиваємо в образ:
# реліз 0.1.1 має вимагати його явно під час запуску.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

LABEL org.opencontainers.image.source="https://github.com/Stanislav-creator-bin-h/engineering-culture-2026"

# Залежності в окремому шарі: зміна src/ не скидає кеш pip install.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Окремий користувач запускає сервіс без прав root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Та сама точка входу, що й локально; хост і порт читає app.config.
EXPOSE 8000
CMD ["python", "-m", "app"]
