from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement

pytestmark = pytest.mark.django_db
OWNER_URLS = ["adjust", "write_off", "return_to_supplier"]
PRICE = "987.65"


@pytest.fixture
def staff(django_user_model):
    return django_user_model.objects.create_user("staff1", password="x")


@pytest.fixture
def owner(django_user_model):
    user = django_user_model.objects.create_user("owner1", password="x")
    user.groups.add(Group.objects.get(name="Owner"))  # made by the data migration
    return user


@pytest.fixture
def batch(staff):
    product = Product.objects.create(name="Panadol", reorder_level=50)
    b = Batch.objects.create(product=product, batch_number="A1",
                             expiry_date=timezone.localdate() + timedelta(days=30),
                             purchase_price=PRICE, mrp="1500.00")
    StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=5, created_by=staff)
    return b


@pytest.mark.parametrize("name", OWNER_URLS + [
    "dashboard", "product_list", "product_add", "supplier_list", "supplier_add", "receive",
    "issue", "alerts_low_stock", "alerts_near_expiry", "alerts_expired", "movement_history"])
def test_anonymous_redirected(client, name):
    r = client.get(reverse(name))
    assert r.status_code == 302 and r.url.startswith(reverse("login"))


def test_anonymous_redirected_from_detail_pages(client, batch):
    for url in (reverse("batch_detail", args=[batch.pk]),
                reverse("product_edit", args=[batch.product_id])):
        assert client.get(url).url.startswith(reverse("login"))


@pytest.mark.parametrize("name", OWNER_URLS)
def test_staff_gets_403(client, staff, batch, name):
    assert not staff.is_superuser and not staff.groups.filter(name="Owner").exists()
    client.force_login(staff)
    assert client.get(reverse(name)).status_code == 403
    data = {"batch": batch.pk, "change": "1", "quantity": "1", "reason": "x"}
    assert client.post(reverse(name), data).status_code == 403
    assert StockMovement.objects.count() == 1


@pytest.mark.parametrize("name", OWNER_URLS)
def test_owner_and_superuser_allowed(client, owner, django_user_model, name):
    boss = django_user_model.objects.create_superuser("boss", password="x")
    for user in (owner, boss):
        client.force_login(user)
        assert client.get(reverse(name)).status_code == 200


def test_staff_never_sees_purchase_price(client, staff, batch):
    client.force_login(staff)
    detail = client.get(reverse("batch_detail", args=[batch.pk]))
    assert "purchase_price" not in detail.context["batch"]
    assert PRICE not in detail.content.decode()
    for name in ("movement_history", "dashboard", "product_list",
                 "alerts_low_stock", "alerts_near_expiry", "issue", "receive"):
        assert PRICE not in client.get(reverse(name)).content.decode(), name


def test_owner_sees_purchase_price(client, owner, batch):
    client.force_login(owner)
    assert PRICE in client.get(reverse("batch_detail", args=[batch.pk])).content.decode()
