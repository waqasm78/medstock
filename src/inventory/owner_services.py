"""Owner stock corrections. Each creates exactly one movement, or nothing."""
from django.db import transaction

from .logic import to_whole_number, validate_adjustment, validate_removal
from .models import StockMovement
from .services import batch_stock


class StockError(Exception):
    def __init__(self, messages):
        self.messages = list(messages)
        super().__init__("; ".join(self.messages))


def _record(user, batch, kind, change, reference="", reason=""):
    return StockMovement.objects.create(
        batch=batch, type=kind, quantity=change, created_by=user,
        reference=(reference or "").strip(), reason=(reason or "").strip(),
    )


def adjust_stock(user, batch, change, reason, reference=""):
    with transaction.atomic():
        errors = validate_adjustment(change, reason, batch_stock(batch))
        if errors:
            raise StockError(errors)
        return _record(user, batch, StockMovement.ADJUSTMENT,
                       to_whole_number(change), reference, reason)


def write_off_stock(user, batch, quantity, reason, reference=""):
    with transaction.atomic():
        errors = validate_removal(quantity, batch_stock(batch), reason, reason_required=True)
        if errors:
            raise StockError(errors)
        return _record(user, batch, StockMovement.WRITE_OFF,
                       -to_whole_number(quantity), reference, reason)


def return_to_supplier(user, batch, quantity, reference="", reason=""):
    with transaction.atomic():
        errors = validate_removal(quantity, batch_stock(batch))
        if errors:
            raise StockError(errors)
        return _record(user, batch, StockMovement.RETURN_TO_SUPPLIER,
                       -to_whole_number(quantity), reference, reason)
