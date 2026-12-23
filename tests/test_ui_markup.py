import re
from datetime import timedelta
from pathlib import Path

import pytest
from django.urls import reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement

pytestmark = pytest.mark.django_db
TEMPLATES = Path(__file__).resolve().parent.parent / "src" / "templates"


@pytest.fixture
def staff_client(client, django_user_model):
    user = django_user_model.objects.create_user("staff1", password="x")
    product = Product.objects.create(name="Panadol", reorder_level=100)
    for number, offset in [("OLD", -1), ("SOON", 10)]:
        batch = Batch.objects.create(
            product=product, batch_number=number, purchase_price="987.65", mrp="1500.00",
            expiry_date=timezone.localdate() + timedelta(days=offset))
        StockMovement.objects.create(batch=batch, type=StockMovement.RECEIPT, quantity=5, created_by=user)
    Product.objects.create(name="Empty")
    client.force_login(user)
    return client


def page(client, name, *args):
    return client.get(reverse(name, args=args)).content.decode()


def test_viewport_and_large_buttons(staff_client):
    html = page(staff_client, "dashboard")
    assert 'name="viewport"' in html
    assert html.count("btn-large") == 2


@pytest.mark.parametrize("name,text", [
    ("alerts_expired", "badge-expired\">Expired"),
    ("alerts_near_expiry", "badge-near\">Near expiry"),
    ("alerts_low_stock", "badge-out\">Out of stock"),
])
def test_alert_badges_and_wrap(staff_client, name, text):
    html = page(staff_client, name)
    assert text in html and "table-wrap" in html


def test_product_and_batch_badges(staff_client):
    html = page(staff_client, "product_list")
    assert "badge-expired" in html and "badge-out" in html
    soon = Batch.objects.get(batch_number="SOON")
    assert "badge-near" in page(staff_client, "batch_detail", soon.pk)


def test_every_table_is_wrapped():
    for path in TEMPLATES.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        assert text.count("<table") <= text.count("table-wrap"), path.name


def test_no_external_assets():
    for path in TEMPLATES.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"<(link|script)[^>]+(href|src)=[\"'](https?:)?//", text), path.name


def test_staff_pages_hide_purchase_price(staff_client):
    for name in ("dashboard", "product_list", "alerts_expired", "alerts_near_expiry", "alerts_low_stock"):
        assert "987.65" not in page(staff_client, name), name
