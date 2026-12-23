"""CSV export rows and the all-or-nothing opening-stock import."""
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from .csv_logic import parse_csv, parse_date, parse_price, safe_cell, validate_opening_rows
from .models import Batch, Product, StockMovement


class ImportRejected(Exception):
    def __init__(self, errors):
        self.errors = errors  # [(row_number, message)]
        super().__init__(str(errors))


def product_rows():
    fields = ["name", "generic_name", "strength", "dosage_form", "pack_size", "manufacturer"]
    yield fields + ["reorder_level", "is_controlled", "is_active"]
    for p in Product.objects.order_by("name", "id"):
        yield [safe_cell(getattr(p, f)) for f in fields] + [p.reorder_level, p.is_controlled, p.is_active]


def batch_rows():
    yield ["product_name", "batch_number", "expiry_date", "stock", "purchase_price", "mrp", "supplier"]
    batches = Batch.objects.select_related("product", "supplier").annotate(
        stock=Coalesce(Sum("movements__quantity"), 0)).order_by("product__name", "expiry_date", "id")
    for b in batches:
        yield [safe_cell(b.product.name), safe_cell(b.batch_number), b.expiry_date.isoformat(), b.stock,
               b.purchase_price, b.mrp, safe_cell(b.supplier.name if b.supplier else "")]


def movement_rows():
    yield ["id", "created_at", "product_name", "batch_number", "type", "quantity",
           "reference", "reason", "note", "user"]
    movements = StockMovement.objects.select_related("batch__product", "created_by").order_by("id")
    for m in movements:
        yield [m.id, timezone.localtime(m.created_at).strftime("%Y-%m-%d %H:%M:%S"),
               safe_cell(m.batch.product.name), safe_cell(m.batch.batch_number), m.type, m.quantity,
               safe_cell(m.reference), safe_cell(m.reason), safe_cell(m.note),
               safe_cell(m.created_by.get_username())]


def import_opening_stock(user, text, today):
    """Validate every row, then save all or nothing. Returns the number of rows imported."""
    rows, errors = parse_csv(text)
    with transaction.atomic():
        products = list(Product.objects.filter(is_active=True))
        existing = set(Batch.objects.values_list("product__name", "batch_number"))
        errors += validate_opening_rows(rows, [p.name for p in products], existing, today)
        if errors:
            raise ImportRejected(sorted(errors, key=lambda e: e[0]))
        by_name = {p.name: p for p in products}
        for _, row in rows:
            batch = Batch.objects.create(
                product=by_name[row["product_name"]], batch_number=row["batch_number"],
                expiry_date=parse_date(row["expiry_date"]),
                purchase_price=parse_price(row["purchase_price"]), mrp=parse_price(row["mrp"]))
            StockMovement.objects.create(
                batch=batch, type=StockMovement.RECEIPT, quantity=int(row["quantity"]),
                reference="OPENING", created_by=user)
    return len(rows)
