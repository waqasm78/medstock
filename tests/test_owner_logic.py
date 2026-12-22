import pytest

from inventory.logic import (
    validate_adjustment, validate_non_negative_result, validate_reason, validate_removal,
)


@pytest.mark.parametrize("blank", ["", "   ", None])
def test_reason_required(blank):
    assert validate_reason(blank) == ["Reason is required"]


def test_non_negative_boundaries():
    assert validate_non_negative_result(5, -5) == []
    assert validate_non_negative_result(5, -6) == ["Stock cannot go below zero"]


@pytest.mark.parametrize("bad", ["0", "", "2.5", "abc"])
def test_adjustment_must_be_non_zero_whole(bad):
    assert validate_adjustment(bad, "count", 5) == ["Adjustment must be a non-zero whole number"]


def test_removal():
    assert validate_removal("5", 5) == []
    assert validate_removal("6", 5) == ["Stock cannot go below zero"]
    assert validate_removal("0", 5) == ["Quantity must be a whole number of 1 or more"]
    assert validate_removal("1", 5, "", reason_required=True) == ["Reason is required"]
