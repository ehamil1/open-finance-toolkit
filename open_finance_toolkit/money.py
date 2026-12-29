"""Explicit decimal arithmetic for financial calculations."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def decimal_value(value, field):
    try:
        d = Decimal(str(value).strip())
        if not d.is_finite():
            raise InvalidOperation
        return d
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field}: expected a finite number, got {value!r}.") from None


def money(value, field="amount"):
    d = decimal_value(value, field)
    try:
        return d.quantize(CENT, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError(f"{field}: amount is too large.") from None


def format_money(d):
    return f"{d:.2f}"
