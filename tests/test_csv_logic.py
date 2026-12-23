from datetime import date

import pytest

from inventory.csv_logic import HEADER, parse_csv, safe_cell, validate_opening_rows

TODAY = date(2026, 12, 22)
HEAD = ",".join(HEADER) + "\n"


def errors(line, names=("A",), existing=frozenset()):
    rows, bad = parse_csv(HEAD + line)
    return bad + validate_opening_rows(rows, list(names), existing, TODAY)


def test_good_row():
    assert errors("A,B1,2027-01-01,5,1.50,2") == []


@pytest.mark.parametrize("line,message", [
    ("Z,B1,2027-01-01,5,1,2", "Product not found"),
    ("A,,2027-01-01,5,1,2", "Batch number is required"),
    ("A,B1,2026-12-22,5,1,2", "Expiry date must be in the future"),
    ("A,B1,01/01/2027,5,1,2", "Invalid date"),
    ("A,B1,2027-02-30,5,1,2", "Invalid date"),
    ("A,B1,2027-01-01,2.5,1,2", "Quantity must be a whole number of 1 or more"),
    ("A,B1,2027-01-01,5,abc,2", "Invalid price"),
    ("A,B1,2027-01-01,5,1,-2", "Invalid price"),
    ("A,B1,2027-01-01,5,1.005,2", "Invalid price"),
    ("A,B1,2027-01-01,5,NaN,2", "Invalid price"),
    ("A,B1,2027-01-01,5,1", "Wrong number of columns"),
])
def test_each_row_error(line, message):
    assert errors(line) == [(1, message)]


def test_numbering_duplicates_existing_and_same_name():
    line = "A,B1,2027-01-01,5,1,2\n"
    assert errors(line + ",,,,,\n" + line) == [(3, "Batch appears twice in this file")]
    assert errors(line, existing={("A", "B1")}) == [(1, "Batch already exists")]
    assert errors(line, names=("A", "A")) == [(1, "More than one product has this name")]


def test_empty_and_wrong_header():
    assert parse_csv(HEAD)[1] == [(0, "The file has no data rows")]
    assert parse_csv("")[1][0][0] == 0
    assert parse_csv("name,qty\nA,1\n")[1][0][0] == 0


@pytest.mark.parametrize("first", ["=", "+", "-", "@"])
def test_safe_cell(first):
    assert safe_cell(first + "x") == "'" + first + "x"
    assert safe_cell("Panadol") == "Panadol" and safe_cell("") == ""
