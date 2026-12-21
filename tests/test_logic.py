"""Pure logic tests: no database, no Django."""
from datetime import date, datetime, timedelta

import pytest

from inventory.logic import (
    allocate_fefo, is_expired, to_whole_number, validate_issue, validate_product, validate_receipt,
)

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


# ---- Ticket 03: FEFO and issue validation ----
def batch(id, days, qty, created=0):
    return {
        "id": id,
        "expiry_date": TODAY + timedelta(days=days),
        "quantity": qty,
        "created_at": datetime(2026, 1, 1, 9, 0) + timedelta(minutes=created),
    }


def test_is_expired_today_and_yesterday():
    assert is_expired(TODAY, TODAY) is False
    assert is_expired(TODAY - timedelta(days=1), TODAY) is True
    assert is_expired(TODAY + timedelta(days=1), TODAY) is False


def test_fefo_prd_example():
    mar, jan, feb = batch("mar", 90, 5), batch("jan", 30, 3), batch("feb", 60, 4)
    assert allocate_fefo([mar, jan, feb], 6, TODAY) == [("jan", 3), ("feb", 3)]


def test_fefo_same_expiry_earlier_created_first():
    later, earlier = batch("later", 30, 5, created=10), batch("earlier", 30, 5, created=1)
    assert allocate_fefo([later, earlier], 4, TODAY) == [("earlier", 4)]


def test_fefo_skips_expired_but_uses_expiry_today():
    expired, today_batch, ok = batch("old", -1, 50), batch("today", 0, 2), batch("ok", 30, 5)
    assert allocate_fefo([expired, ok, today_batch], 4, TODAY) == [("today", 2), ("ok", 2)]


def test_fefo_skips_zero_stock():
    assert allocate_fefo([batch("empty", 10, 0), batch("a", 20, 3)], 2, TODAY) == [("a", 2)]


def test_fefo_insufficient_raises_exact_text():
    with pytest.raises(ValueError) as exc:
        allocate_fefo([batch("a", 30, 3), batch("old", -5, 100)], 4, TODAY)
    assert str(exc.value) == "Not enough stock"


def test_fefo_exact_fit_and_one_unit_boundaries():
    batches = [batch("a", 10, 3), batch("b", 20, 4)]
    assert allocate_fefo(batches, 7, TODAY) == [("a", 3), ("b", 4)]
    assert allocate_fefo(batches, 6, TODAY) == [("a", 3), ("b", 3)]
    with pytest.raises(ValueError):
        allocate_fefo(batches, 8, TODAY)


def test_fefo_does_not_modify_input():
    batches = [batch("b", 20, 4), batch("a", 10, 3)]
    snapshot = [dict(b) for b in batches]
    allocate_fefo(batches, 5, TODAY)
    assert batches == snapshot


@pytest.mark.parametrize("bad", [0, -1, "-1", "2.5", 2.5, "abc", "", None])
def test_validate_issue_bad_quantity(bad):
    assert validate_issue(bad, False, False) == ["Quantity must be a whole number of 1 or more"]


def test_validate_issue_good_quantity():
    assert validate_issue("3", False, False) == []


def test_validate_issue_controlled_rules():
    msg = "Only the Owner can issue controlled products"
    assert validate_issue(1, True, False) == [msg]
    assert validate_issue(1, True, True) == []
    assert validate_issue(1, False, False) == []
    assert validate_issue(0, True, False) == ["Quantity must be a whole number of 1 or more", msg]
