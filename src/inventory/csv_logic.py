"""Pure CSV rules. Standard library only. No framework imports in this file."""
import csv
import io
import re
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from .logic import validate_receipt

HEADER = ["product_name", "batch_number", "expiry_date", "quantity", "purchase_price", "mrp"]
# Suggested wording (not in PRD 3.8).
BAD_HEADER = "The first line must be exactly: " + ",".join(HEADER)
NO_ROWS = "The file has no data rows"
EXPIRY_FUTURE = "Expiry date must be in the future"


def safe_cell(value):
    """Stop Excel running a text value as a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def parse_csv(text):
    """Return (rows, errors). rows = [(row_number, dict)]; row 1 is the first data row."""
    try:
        lines = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error:
        return [], [(0, "The file is not a valid CSV")]
    if not lines or lines[0] != HEADER:
        return [], [(0, BAD_HEADER)]
    rows, errors = [], []
    for number, cells in enumerate(lines[1:], start=1):
        if not any(c.strip() for c in cells):
            continue  # Excel often leaves ",,,,," lines
        if len(cells) != len(HEADER):
            errors.append((number, "Wrong number of columns"))
        else:
            rows.append((number, dict(zip(HEADER, (c.strip() for c in cells)))))
    if not rows and not errors:
        errors.append((0, NO_ROWS))
    return rows, errors


def parse_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or ""):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def parse_price(text):
    """Non-negative, at most 2 decimals, fits the database column. Else None."""
    try:
        value = Decimal(text)
    except (InvalidOperation, TypeError):
        return None
    if not value.is_finite() or value < 0 or value >= Decimal("100000000"):
        return None
    return value if value == value.quantize(Decimal("0.01")) else None


def validate_opening_rows(rows, known_products, existing_batches, today):
    """known_products: list of active product names (repeats kept).
    existing_batches: set of (product_name, batch_number). Returns [(row, message)]."""
    names = Counter(known_products)
    seen, errors = set(), []
    for number, row in rows:
        name, batch = row["product_name"], row["batch_number"]
        messages = []
        if names[name] == 0:
            messages.append("Product not found")
        elif names[name] > 1:
            messages.append("More than one product has this name")
        expiry = parse_date(row["expiry_date"])
        check = expiry
        if expiry is None:
            messages.append("Invalid date")
            check = today + timedelta(days=1)  # avoid a second date message
        messages += validate_receipt(batch, check, row["quantity"], today)
        if parse_price(row["purchase_price"]) is None or parse_price(row["mrp"]) is None:
            messages.append("Invalid price")
        if batch:
            if (name, batch) in seen:
                messages.append("Batch appears twice in this file")
            if (name, batch) in existing_batches:
                messages.append("Batch already exists")
            seen.add((name, batch))
        errors += [(number, m) for m in messages]
    return errors
