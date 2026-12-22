"""Pure business rules for MedStock.

Standard library only. No framework imports in this file.
"""
from datetime import timedelta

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


# ---- Ticket 03: issue stock (FEFO) ----
QUANTITY_INVALID = "Quantity must be a whole number of 1 or more"
NOT_ENOUGH_STOCK = "Not enough stock"
# Not in PRD 3.8 (suggested wording).
CONTROLLED_OWNER_ONLY = "Only the Owner can issue controlled products"


def is_expired(expiry_date, today):
    """Expired means expiry_date < today. A batch expiring today is still usable."""
    return expiry_date < today


def allocate_fefo(batches, quantity, today):
    """First-Expiry-First-Out allocation.

    batches: iterable of dicts with id, expiry_date, quantity (stock on hand), created_at.
    Returns a list of (batch_id, qty_taken). Never changes its input.
    Raises ValueError("Not enough stock") when non-expired stock is short.
    """
    usable = [
        b for b in batches
        if b["quantity"] > 0 and not is_expired(b["expiry_date"], today)
    ]
    usable.sort(key=lambda b: (b["expiry_date"], b["created_at"]))

    remaining = quantity
    allocation = []
    for batch in usable:
        if remaining <= 0:
            break
        take = min(batch["quantity"], remaining)
        allocation.append((batch["id"], take))
        remaining -= take

    if remaining > 0:
        raise ValueError(NOT_ENOUGH_STOCK)
    return allocation


def validate_issue(quantity, is_controlled, is_owner):
    """Return a list of error messages (empty list = valid)."""
    errors = []
    qty = to_whole_number(quantity)
    if qty is None or qty < 1:
        errors.append(QUANTITY_INVALID)
    if is_controlled and not is_owner:
        errors.append(CONTROLLED_OWNER_ONLY)
    return errors


# ---- Ticket 04: alerts ----
def is_near_expiry(expiry_date, today, window_days=90):
    """Not expired AND expiring within window_days. Today and day 90 are near; day 91 is not."""
    return today <= expiry_date <= today + timedelta(days=window_days)


def available_quantity(batches, today):
    """Sum of 'quantity' over NON-expired batches (expiry today is still usable)."""
    return sum(b["quantity"] for b in batches if not is_expired(b["expiry_date"], today))


def is_low_stock(available, reorder_level):
    """Low stock when available <= reorder level."""
    return available <= reorder_level


def expired_quantity(batches, today):
    """Sum of 'quantity' over EXPIRED batches (still on the shelf, not usable)."""
    return sum(b["quantity"] for b in batches if is_expired(b["expiry_date"], today))


# ---- Ticket 05: owner stock corrections ----
REASON_REQUIRED = "Reason is required"
# The next two are not in PRD 3.8 (suggested wording).
BELOW_ZERO = "Stock cannot go below zero"
ADJUSTMENT_INVALID = "Adjustment must be a non-zero whole number"


def validate_reason(reason):
    return [] if reason and str(reason).strip() else [REASON_REQUIRED]


def validate_non_negative_result(current_stock, change):
    return [BELOW_ZERO] if current_stock + change < 0 else []


def validate_adjustment(change, reason, current_stock):
    value = to_whole_number(change)
    if value is None or value == 0:
        errors = [ADJUSTMENT_INVALID]
    else:
        errors = validate_non_negative_result(current_stock, value)
    return errors + validate_reason(reason)


def validate_removal(quantity, current_stock, reason=None, reason_required=False):
    """For write-off and return to supplier."""
    qty = to_whole_number(quantity)
    if qty is None or qty < 1:
        errors = [QUANTITY_INVALID]
    else:
        errors = validate_non_negative_result(current_stock, -qty)
    if reason_required:
        errors += validate_reason(reason)
    return errors
