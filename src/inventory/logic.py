"""Pure business rules for MedStock.

Standard library only. No framework imports in this file.
"""

NAME_REQUIRED = "Name is required"
# Not in PRD 3.8 (suggested wording).
REORDER_LEVEL_INVALID = "Reorder level must be a whole number of 0 or more"


def _is_whole_number_at_least(value, minimum):
    """True for an int, or a string of plain digits, that is >= minimum."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value >= minimum
    if isinstance(value, str):
        text = value.strip()
        return text.isascii() and text.isdigit() and int(text) >= minimum
    return False


def validate_product(name, reorder_level):
    """Return a list of error messages (empty list means valid)."""
    errors = []
    if name is None or str(name).strip() == "":
        errors.append(NAME_REQUIRED)
    if not _is_whole_number_at_least(reorder_level, 0):
        errors.append(REORDER_LEVEL_INVALID)
    return errors


# Standard library only. NO Django imports.

def to_whole_number(value):
    """Return value as an int if it is a whole number, else None.
    Accepts ints and text such as "10" or "-3". Rejects "2.5", "abc", "", None, True."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    text = str(value).strip()
    body = text[1:] if text[:1] in ("+", "-") else text
    if body.isascii() and body.isdigit():
        return int(text)
    return None


def validate_receipt(batch_number, expiry_date, quantity, today, existing_expiry=None):
    """Return a list of error messages (empty list = valid). Never reads the clock."""
    errors = []

    if batch_number is None or not str(batch_number).strip():
        errors.append("Batch number is required")

    qty = to_whole_number(quantity)
    if qty is None or qty < 1:
        errors.append("Quantity must be a whole number of 1 or more")

    # A missing expiry also uses this message (assumption; confirm with the owner).
    if expiry_date is None or expiry_date <= today:
        errors.append("Expiry date must be in the future")

    if (
        existing_expiry is not None
        and expiry_date is not None
        and expiry_date != existing_expiry
    ):
        errors.append("Expiry date does not match this batch")

    return errors
