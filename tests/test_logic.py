"""Pure logic tests: no database, no Django."""
from inventory.logic import validate_product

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
