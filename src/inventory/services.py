# Database work lives here. Business RULES live in logic.py.
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce

from .logic import (
    allocate_fefo, available_quantity, expired_quantity, is_expired, is_low_stock, is_near_expiry,
    to_whole_number, validate_issue, validate_receipt,
)
from .models import Batch, Product, StockMovement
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


def alert_data(today):
    """One source of truth for the dashboard AND the three alert pages."""
    totals = dict(
        StockMovement.objects.order_by().values_list("batch_id").annotate(t=Sum("quantity"))
    )
    batches = list(Batch.objects.select_related("product").order_by("expiry_date", "created_at"))

    near, expired, by_product = [], [], {}
    for b in batches:
        stock = totals.get(b.id, 0)
        by_product.setdefault(b.product_id, []).append(
            {"expiry_date": b.expiry_date, "quantity": stock}
        )
        if stock <= 0:
            continue
        if is_expired(b.expiry_date, today):
            expired.append({"batch": b, "stock": stock})
        elif is_near_expiry(b.expiry_date, today):
            near.append({"batch": b, "stock": stock})

    low = []
    for p in Product.objects.filter(is_active=True).order_by("name"):
        available = available_quantity(by_product.get(p.id, []), today)
        if is_low_stock(available, p.reorder_level):
            low.append({"product": p, "available": available})

    return {
        "low_stock_products": low,
        "near_expiry_batches": near,
        "expired_batches": expired,
        "total_products": Product.objects.count(),
    }


def product_stock(today):
    """{product_id: {"available": usable units, "expired": expired units still on hand}}"""
    totals = dict(
        StockMovement.objects.order_by().values_list("batch_id").annotate(t=Sum("quantity"))
    )
    by_product = {}
    for b in Batch.objects.all():
        by_product.setdefault(b.product_id, []).append(
            {"expiry_date": b.expiry_date, "quantity": totals.get(b.id, 0)}
        )
    return {
        pid: {"available": available_quantity(rows, today), "expired": expired_quantity(rows, today)}
        for pid, rows in by_product.items()
    }
