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
