"""Pure logic tests: no database, no Django."""
from datetime import date, timedelta

import pytest

from inventory.logic import to_whole_number, validate_product, validate_receipt

NAME = "Name is required"
REORDER = "Reorder level must be a whole number of 0 or more"


def test_empty_name():
    assert validate_product("", 0) == [NAME]


def test_spaces_only_name():
    assert validate_product("   ", 0) == [NAME]


def test_none_name():
    assert validate_product(None, 0) == [NAME]


def test_valid_name_and_zero_reorder():
    assert validate_product("Panadol", 0) == []
    assert validate_product("Panadol", "0") == []


def test_valid_reorder_levels():
    for level in (0, 25, "0", "25", " 7 "):
        assert validate_product("Panadol", level) == [], level


def test_invalid_reorder_levels():
    for level in (-1, "-1", 2.5, "2.5", "abc", "", None, True, "١٢"):
        assert validate_product("Panadol", level) == [REORDER], level


def test_both_errors_returned():
    assert validate_product("", -1) == [NAME, REORDER]


# ---- Ticket 02: receipt validation ----
TODAY = date(2026, 12, 21)
FUTURE = TODAY + timedelta(days=180)


def test_valid_receipt_has_no_errors():
    assert validate_receipt("A1", FUTURE, 10, TODAY) == []


def test_blank_batch_number():
    for blank in ("", "   ", None):
        assert validate_receipt(blank, FUTURE, 10, TODAY) == ["Batch number is required"]


@pytest.mark.parametrize("bad", [0, -3, "2.5", 2.5, "abc", "", None, "0", "-1"])
def test_bad_quantity(bad):
    assert validate_receipt("A1", FUTURE, bad, TODAY) == [
        "Quantity must be a whole number of 1 or more"
    ]


@pytest.mark.parametrize("good", [1, "1", " 25 ", "+4"])
def test_good_quantity(good):
    assert validate_receipt("A1", FUTURE, good, TODAY) == []


def test_expiry_today_rejected():
    assert validate_receipt("A1", TODAY, 5, TODAY) == ["Expiry date must be in the future"]


def test_expiry_yesterday_rejected():
    assert validate_receipt("A1", TODAY - timedelta(days=1), 5, TODAY) == [
        "Expiry date must be in the future"
    ]


def test_expiry_tomorrow_accepted():
    assert validate_receipt("A1", TODAY + timedelta(days=1), 5, TODAY) == []


def test_missing_expiry_uses_future_message():
    assert validate_receipt("A1", None, 5, TODAY) == ["Expiry date must be in the future"]


def test_matching_existing_expiry_ok():
    assert validate_receipt("A1", FUTURE, 5, TODAY, existing_expiry=FUTURE) == []


def test_mismatching_existing_expiry():
    other = FUTURE + timedelta(days=30)
    assert validate_receipt("A1", FUTURE, 5, TODAY, existing_expiry=other) == [
        "Expiry date does not match this batch"
    ]


def test_multiple_errors_returned_together():
    errors = validate_receipt("", TODAY, 0, TODAY)
    assert errors == [
        "Batch number is required",
        "Quantity must be a whole number of 1 or more",
        "Expiry date must be in the future",
    ]


def test_to_whole_number():
    assert to_whole_number("10") == 10
    assert to_whole_number(7) == 7
    assert to_whole_number("2.5") is None
    assert to_whole_number(True) is None
    assert to_whole_number(None) is None
