from decimal import Decimal

import pytest

from inventory.money import percent_of, round2, round4


@pytest.mark.parametrize("value,expected", [
    ("0.005", "0.01"), ("0.004", "0.00"), ("2.675", "2.68"), ("1.125", "1.13"),
    ("-0.005", "-0.01"), ("7", "7.00"),
])
def test_round2_half_up(value, expected):
    assert str(round2(Decimal(value))) == expected


def test_round4_half_up():
    assert str(round4(Decimal("1.00005"))) == "1.0001"
    assert str(round4(Decimal("1.00004"))) == "1.0000"


def test_percent_of():
    assert percent_of(Decimal("850.00"), Decimal("5")) == Decimal("42.50")
    assert percent_of(Decimal("0.10"), Decimal("5")) == Decimal("0.01")
    assert percent_of(100, 0) == Decimal("0.00")


@pytest.mark.parametrize("call", [
    lambda: round2(0.005), lambda: round4(1.5), lambda: percent_of(Decimal("10"), 2.5),
])
def test_float_refused(call):
    with pytest.raises(TypeError):
        call()
