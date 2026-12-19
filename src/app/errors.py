"""Public validation errors; legacy detail remains available for existing clients."""

from fastapi import Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

REASONS = {
    "string_too_short": "Введіть непорожній текст.",
    "string_too_long": "Скоротіть текст до дозволеної довжини.",
    "enum": "Оберіть один із дозволених статусів: new, in_progress, done.",
    "int_parsing": "Введіть ціле число.",
    "int_from_float": "Введіть ціле число.",
    "greater_than_equal": "Введіть невід'ємне число.",
    "missing": "Заповніть обов'язкове поле.",
    "json_invalid": "Передайте коректний JSON.",
    "string_type": "Передайте текстове значення.",
    "value_error": "Поле не може бути null; пропустіть його, щоб зберегти значення.",
}


async def validation_error(request: Request, exc: RequestValidationError):
    legacy = [
        {key: value for key, value in error.items() if key in {"type", "loc", "msg"}}
        for error in exc.errors()
    ]
    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"] if part != "body"),
            "reason": REASONS.get(error["type"], "Перевірте значення цього поля."),
        }
        for error in exc.errors()
    ]
    return JSONResponse({"detail": legacy, "errors": errors}, status_code=422)


async def public_http_error(request: Request, exc: HTTPException):
    if exc.status_code == 422:
        return JSONResponse(
            {"detail": exc.detail, "errors": [{"field": "query", "reason": str(exc.detail)}]},
            status_code=422,
            headers=exc.headers,
        )
    return await http_exception_handler(request, exc)
