"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди і відрефакторений
без зміни зовнішньої поведінки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_ORDER_THRESHOLD = 1000
MID_ORDER_THRESHOLD = 500
CUSTOMER_DISCOUNTS: dict[str, tuple[float, float]] = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}

PROMO_WELCOME_CODE = "WELCOME"
PROMO_WELCOME_RATE = 0.05
PROMO_SPRING_CODE = "SPRING"
PROMO_SPRING_THRESHOLD = 300
PROMO_SPRING_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DISCOUNT_DELIVERY = 100
INTERNATIONAL_STANDARD_DELIVERY = 150


def _calculate_subtotal(items: list[dict[str, float | int]]) -> float:
    """Обчислює суму позицій з урахуванням гуртової знижки від 10 одиниць."""
    total = 0.0
    for item in items:
        quantity = item["quantity"]
        price = item["price"]
        if quantity <= 0 or price <= 0:
            continue
        line = price * quantity
        if quantity >= BULK_QUANTITY_THRESHOLD:
            line -= line * BULK_DISCOUNT_RATE
        total += line
    return total


def _apply_customer_discount(total: float, customer_type: str) -> float:
    """Застосовує рівневу знижку залежно від типу клієнта та суми."""
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, mid_rate = rates
    if total > HIGH_ORDER_THRESHOLD:
        return total - total * high_rate
    if total > MID_ORDER_THRESHOLD:
        return total - total * mid_rate
    return total


def _apply_promo_code(total: float, promo_code: str | None) -> float:
    """Застосовує промокод, якщо умови акції виконані."""
    if promo_code == PROMO_WELCOME_CODE:
        return total - total * PROMO_WELCOME_RATE
    if promo_code == PROMO_SPRING_CODE and total > PROMO_SPRING_THRESHOLD:
        return total - PROMO_SPRING_DISCOUNT
    return total


def _calculate_delivery(total: float, region: str) -> float:
    """Повертає вартість доставки залежно від регіону та суми після знижок."""
    if region == "local":
        return 0.0
    if region == "national":
        return 0.0 if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_DISCOUNT_DELIVERY
    return INTERNATIONAL_STANDARD_DELIVERY


def calculate_order_total(
    items: list[dict[str, float | int]],
    customer_type: str,
    promo_code: str | None,
    region: str,
) -> float:
    """Розраховує фінальну суму замовлення зі знижками, промокодом і доставкою."""
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    return round(max(0.0, total), 2)
