"""Pure money rounding (PKR). Standard library only. No framework imports."""
from decimal import ROUND_HALF_UP, Decimal


def _decimal(value):
    if isinstance(value, float):
        raise TypeError("Use Decimal, int or text for money, never float")
    return Decimal(value)


def round2(value):
    """Money: 2 decimal places, half up."""
    return _decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def round4(value):
    """Unit cost: 4 decimal places, half up."""
    return _decimal(value).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def percent_of(amount, percent):
    """percent % of amount, as money (2 places, half up)."""
    return round2(_decimal(amount) * _decimal(percent) / 100)
