from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from inventory import services
from inventory.models import Batch, Product, StockMovement
from inventory.services import ReceiptError, batch_stock, receive_stock

pytestmark = pytest.mark.django_db

def local_today():
    return timezone.localdate()


def days_ahead(n):
    return local_today() + timedelta(days=n)


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user("staff1", password="x")


@pytest.fixture
def product():
    return Product.objects.create(name="Panadol")


@pytest.fixture
def logged_in(client, user):
    client.force_login(user)
    return client


def post_data(product, **over):
    data = {
        "product": product.pk, "supplier": "", "batch_number": "A1",
        "expiry_date": days_ahead(180).isoformat(), "quantity": "10",
        "purchase_price": "123.45", "mrp": "150.00", "reference": "BILL-1",
    }
    data.update(over)
    return data


def counts():
    return Batch.objects.count(), StockMovement.objects.count()


def test_success_creates_one_batch_one_movement(logged_in, product, user):
    r = logged_in.post(reverse("receive"), post_data(product))
    assert r.status_code == 302
    assert counts() == (1, 1)
    m = StockMovement.objects.get()
    assert (m.type, m.quantity, m.created_by, m.reference) == ("RECEIPT", 10, user, "BILL-1")


def test_second_receipt_adds_movement_only(logged_in, product):
    logged_in.post(reverse("receive"), post_data(product))
    logged_in.post(reverse("receive"), post_data(product, quantity="5"))
    assert counts() == (1, 2)
    assert batch_stock(Batch.objects.get()) == 15


def test_mismatched_expiry_rejected_zero_new_rows(logged_in, product):
    logged_in.post(reverse("receive"), post_data(product))
    other = days_ahead(210).isoformat()
    r = logged_in.post(reverse("receive"), post_data(product, expiry_date=other))
    assert b"Expiry date does not match this batch" in r.content
    assert counts() == (1, 1)


@pytest.mark.parametrize("days", [-1, 0])
def test_past_or_today_expiry_rejected(logged_in, product, days):
    r = logged_in.post(reverse("receive"), post_data(product, expiry_date=days_ahead(days).isoformat()))
    assert b"Expiry date must be in the future" in r.content
    assert counts() == (0, 0)


@pytest.mark.parametrize("field,value,message", [
    ("quantity", "0", "Quantity must be a whole number of 1 or more"),
    ("quantity", "-3", "Quantity must be a whole number of 1 or more"),
    ("quantity", "2.5", "Quantity must be a whole number of 1 or more"),
    ("quantity", "", "Quantity must be a whole number of 1 or more"),
    ("batch_number", "", "Batch number is required"),
])
def test_rejections_show_exact_message_and_change_nothing(logged_in, product, field, value, message):
    r = logged_in.post(reverse("receive"), post_data(product, **{field: value}))
    assert message.encode() in r.content
    assert counts() == (0, 0)


def test_failed_receipt_rolls_back(user, product, monkeypatch):
    class Boom:
        class objects:
            @staticmethod
            def create(**kwargs):
                raise RuntimeError("simulated failure after batch creation")
        RECEIPT = "RECEIPT"

    monkeypatch.setattr(services, "StockMovement", Boom)
    with pytest.raises(RuntimeError):
        receive_stock(user, product, "A1", days_ahead(180), 10, "1.00", "2.00", None, "", local_today())
    assert Batch.objects.count() == 0
    assert StockMovement.objects.count() == 0


def test_service_raises_receipt_error_with_messages(user, product):
    with pytest.raises(ReceiptError) as exc:
        receive_stock(user, product, "", local_today(), 0, "1.00", "2.00", None, "", local_today())
    assert "Batch number is required" in exc.value.messages
    assert counts() == (0, 0)


def test_anonymous_redirected_to_login(client):
    r = client.get(reverse("receive"))
    assert r.status_code == 302
    assert r.url.startswith(reverse("login"))


def test_inactive_product_not_selectable(logged_in):
    inactive = Product.objects.create(name="Old", is_active=False)
    r = logged_in.get(reverse("receive"))
    assert inactive not in r.context["form"].fields["product"].queryset
    r = logged_in.post(reverse("receive"), post_data(inactive))
    assert counts() == (0, 0)
