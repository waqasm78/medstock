# Database work lives here. Business RULES live in logic.py.
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce

from .logic import allocate_fefo, to_whole_number, validate_issue, validate_receipt
from .models import Batch, StockMovement
from .permissions import is_owner


class ReceiptError(Exception):
    """Raised when a receipt fails validation. `messages` holds the exact texts."""

    def __init__(self, messages):
        self.messages = list(messages)
        super().__init__("; ".join(self.messages))


def batch_stock(batch):
    """Stock on hand = sum of the batch's movement quantities (0 if none)."""
    return batch.movements.aggregate(total=Sum("quantity"))["total"] or 0


def receive_stock(user, product, batch_number, expiry_date, quantity,
                  purchase_price, mrp, supplier, reference, today):
    """All-or-nothing receipt. Returns the new RECEIPT movement.
    On any failure nothing is saved (no batch, no movement)."""
    batch_number = (batch_number or "").strip()

    with transaction.atomic():
        batch = Batch.objects.filter(product=product, batch_number=batch_number).first()
        existing_expiry = batch.expiry_date if batch else None

        errors = validate_receipt(batch_number, expiry_date, quantity, today, existing_expiry)
        if errors:
            raise ReceiptError(errors)

        if batch is None:
            batch = Batch.objects.create(
                product=product,
                batch_number=batch_number,
                expiry_date=expiry_date,
                purchase_price=purchase_price,
                mrp=mrp,
                supplier=supplier,
            )

        return StockMovement.objects.create(
            batch=batch,
            type=StockMovement.RECEIPT,
            quantity=to_whole_number(quantity),
            reference=(reference or "").strip(),
            created_by=user,
        )


class IssueError(Exception):
    """Raised when an issue fails. `messages` holds the exact texts."""

    def __init__(self, messages):
        self.messages = list(messages)
        super().__init__("; ".join(self.messages))


def product_batches_with_stock(product):
    """Batch dicts for allocate_fefo(); quantity = sum of the batch's movements."""
    rows = Batch.objects.filter(product=product).annotate(
        stock=Coalesce(Sum("movements__quantity"), 0)
    )
    return [
        {"id": b.id, "expiry_date": b.expiry_date, "quantity": b.stock, "created_at": b.created_at}
        for b in rows
    ]


def issue_stock(user, product, quantity, reference, today):
    """All-or-nothing FEFO issue. Returns the list of ISSUE movements created.
    On any failure nothing is saved."""
    errors = validate_issue(quantity, product.is_controlled, is_owner(user))
    if errors:
        raise IssueError(errors)
    qty = to_whole_number(quantity)

    with transaction.atomic():
        try:
            allocation = allocate_fefo(product_batches_with_stock(product), qty, today)
        except ValueError as exc:  # "Not enough stock"
            raise IssueError([str(exc)])

        return [
            StockMovement.objects.create(
                batch_id=batch_id,
                type=StockMovement.ISSUE,
                quantity=-taken,
                reference=(reference or "").strip(),
                created_by=user,
            )
            for batch_id, taken in allocation
        ]
