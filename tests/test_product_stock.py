from datetime import date, timedelta

import pytest
from django.utils import timezone

from inventory.logic import expired_quantity
from inventory.models import Batch, Product, StockMovement
from inventory.services import product_stock

TODAY = date(2026, 12, 22)


def test_expired_quantity_only_counts_expired():
    batches = [
        {"expiry_date": TODAY - timedelta(days=1), "quantity": 4},
        {"expiry_date": TODAY, "quantity": 9},
        {"expiry_date": TODAY + timedelta(days=5), "quantity": 7},
    ]
    assert expired_quantity(batches, TODAY) == 4
    assert expired_quantity([], TODAY) == 0


@pytest.mark.django_db
def test_products_page_shows_available_and_expired(client, django_user_model):
    user = django_user_model.objects.create_user("staff1", password="x")
    p = Product.objects.create(name="Augmentin")
    today = timezone.localdate()
    for number, offset, qty in [("OLD", -1, 4), ("OK", 60, 6)]:
        b = Batch.objects.create(product=p, batch_number=number, expiry_date=today + timedelta(days=offset),
                                 purchase_price="123.45", mrp="150.00")
        StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=qty, created_by=user)
    assert product_stock(today)[p.id] == {"available": 6, "expired": 4}
    client.force_login(user)
    r = client.get("/products/")
    row = r.context["products"][0]
    assert (row.available, row.expired_qty) == (6, 4)
    assert "123.45" not in r.content.decode()
