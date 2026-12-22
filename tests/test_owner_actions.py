from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement
from inventory.services import alert_data, batch_stock

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner(django_user_model, client):
    user = django_user_model.objects.create_superuser("boss", password="x")
    client.force_login(user)
    return user


def make_batch(user, name="Panadol", days=30):
    product = Product.objects.create(name=name)
    b = Batch.objects.create(product=product, batch_number=name + "-1",
                             expiry_date=timezone.localdate() + timedelta(days=days),
                             purchase_price="10.00", mrp="15.00")
    StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=5, created_by=user)
    return b


@pytest.mark.parametrize("url,data,kind,change", [
    ("adjust", {"change": "3", "reason": "count"}, "ADJUSTMENT", 3),
    ("adjust", {"change": "-5", "reason": "count"}, "ADJUSTMENT", -5),
    ("write_off", {"quantity": "2", "reason": "damaged"}, "WRITE_OFF", -2),
    ("return_to_supplier", {"quantity": "4"}, "RETURN_TO_SUPPLIER", -4),
])
def test_action_creates_one_movement(client, owner, url, data, kind, change):
    b = make_batch(owner)
    assert client.post(reverse(url), {"batch": b.pk, **data}).status_code == 302
    assert StockMovement.objects.count() == 2
    m = StockMovement.objects.get(type=kind)
    assert (m.quantity, m.created_by) == (change, owner)


@pytest.mark.parametrize("url,data,message", [
    ("adjust", {"change": "-999", "reason": "x"}, "Stock cannot go below zero"),
    ("adjust", {"change": "1", "reason": "  "}, "Reason is required"),
    ("write_off", {"quantity": "1", "reason": ""}, "Reason is required"),
    ("write_off", {"quantity": "6", "reason": "x"}, "Stock cannot go below zero"),
    ("return_to_supplier", {"quantity": "6"}, "Stock cannot go below zero"),
])
def test_rejected_changes_nothing(client, owner, url, data, message):
    b = make_batch(owner)
    r = client.post(reverse(url), {"batch": b.pk, **data})
    assert message in r.content.decode()
    assert StockMovement.objects.count() == 1 and batch_stock(b) == 5


def test_write_off_expired_leaves_expired_page(client, owner):
    b = make_batch(owner, days=-1)
    client.post(reverse("write_off"), {"batch": b.pk, "quantity": "5", "reason": "expired"})
    assert alert_data(timezone.localdate())["expired_batches"] == []


def test_failed_save_leaves_no_movement(client, owner, monkeypatch):
    b = make_batch(owner)

    def boom(**kwargs):
        raise RuntimeError("simulated")

    monkeypatch.setattr(StockMovement.objects, "create", boom)
    with pytest.raises(RuntimeError):
        client.post(reverse("write_off"), {"batch": b.pk, "quantity": "1", "reason": "x"})
    assert batch_stock(b) == 5


def test_history_filters(client, owner):
    a, b = make_batch(owner, "Aaa"), make_batch(owner, "Bbb")
    for query in (f"?product={a.product_id}", f"?batch={a.pk}"):
        rows = client.get(reverse("movement_history") + query).context["rows"]
        assert [r["batch_id"] for r in rows] == [a.pk]
        assert rows[0]["created_by__username"] == "boss" and rows[0]["created_at"]
    assert len(client.get(reverse("movement_history")).context["rows"]) == 2
