"""Acceptance rows (PRD section 7) that the earlier tests did not fully cover."""
from datetime import timedelta

import pytest
from django.core.management import call_command
from django.urls import URLResolver, get_resolver, reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement

pytestmark = pytest.mark.django_db

PUBLIC_URLS = {"login", "logout"}


def app_url_names(patterns, namespace=""):
    """Every app URL name under the root urlconf (Django admin has its own checks)."""
    for p in patterns:
        if isinstance(p, URLResolver):
            if p.namespace == "admin":
                continue
            inner = f"{namespace}{p.namespace}:" if p.namespace else namespace
            yield from app_url_names(p.url_patterns, inner)
        else:
            assert p.name, f"Give this URL a name: {p.pattern}"
            if p.name not in PUBLIC_URLS:
                yield namespace + p.name


OWNER_URLS = {
    "adjust", "write_off", "return_to_supplier", "csv_tools", "csv_import",
    "export_products", "export_batches", "export_movements",
}
ALL_URLS = sorted(app_url_names(get_resolver().url_patterns))
STAFF_URLS = [name for name in ALL_URLS if name not in OWNER_URLS]
PRICE = "987.65"


def days(n):
    return timezone.localdate() + timedelta(days=n)


@pytest.fixture
def staff(django_user_model):
    return django_user_model.objects.create_user("staff1", password="x")


@pytest.fixture
def boss(django_user_model):
    return django_user_model.objects.create_superuser("boss", password="x")


@pytest.fixture
def batch(boss):
    product = Product.objects.create(name="Panadol", reorder_level=50)
    b = Batch.objects.create(product=product, batch_number="A1", expiry_date=days(30),
                             purchase_price=PRICE, mrp="1500.00")
    StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=5, created_by=boss)
    return b


def url_for(name, batch):
    if name == "product_edit":
        return reverse(name, args=[batch.product_id])
    if name == "batch_detail":
        return reverse(name, args=[batch.pk])
    return reverse(name)


@pytest.mark.parametrize("name", ALL_URLS)
def test_every_app_url_requires_login(client, batch, name):
    response = client.get(url_for(name, batch))
    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))


@pytest.mark.parametrize("name", sorted(OWNER_URLS))
def test_every_owner_url_is_403_for_staff(client, staff, batch, name):
    client.force_login(staff)
    assert client.get(url_for(name, batch)).status_code == 403


@pytest.mark.parametrize("name", STAFF_URLS)
def test_no_purchase_price_on_any_staff_page(client, staff, batch, name):
    client.force_login(staff)
    response = client.get(url_for(name, batch))
    assert response.status_code == 200
    assert PRICE not in response.content.decode()


def receive_data(batch, **changes):
    data = {"product": batch.product_id, "batch_number": "NEW", "expiry_date": days(100).isoformat(),
            "quantity": "1", "purchase_price": "1.00", "mrp": "2.00"}
    data.update(changes)
    return data


@pytest.mark.parametrize("message,name,changes", [
    ("Name is required", "product_add", {"name": "", "reorder_level": "0"}),
    ("Batch number is required", "receive", {"batch_number": ""}),
    ("Expiry date must be in the future", "receive", {"expiry_date": "2000-01-01"}),
    ("Quantity must be a whole number of 1 or more", "receive", {"quantity": "0"}),
    ("Expiry date does not match this batch", "receive", {"batch_number": "A1"}),
    ("Not enough stock", "issue", {"quantity": "999"}),
    ("Reason is required", "write_off", {"quantity": "1", "reason": ""}),
    ("Reason is required", "adjust", {"change": "1", "reason": ""}),
])
def test_exact_messages_through_the_forms(client, boss, batch, message, name, changes):
    client.force_login(boss)
    if name == "receive":
        data = receive_data(batch, **changes)
    else:
        data = {"product": batch.product_id, "batch": batch.pk, **changes}
    response = client.post(reverse(name), data)
    assert response.status_code == 200
    assert message in response.content.decode()
    assert (Product.objects.count(), Batch.objects.count(), StockMovement.objects.count()) == (1, 1, 1)


def test_admin_cannot_add_edit_or_delete_movements(client, boss, batch):
    client.force_login(boss)
    movement = StockMovement.objects.get()
    add = reverse("admin:inventory_stockmovement_add")
    change = reverse("admin:inventory_stockmovement_change", args=[movement.pk])
    delete = reverse("admin:inventory_stockmovement_delete", args=[movement.pk])

    assert client.get(add).status_code == 403
    assert client.post(change, {"quantity": "99"}).status_code == 403
    assert client.post(delete, {"post": "yes"}).status_code == 403
    client.post(reverse("admin:inventory_stockmovement_changelist"),
                {"action": "delete_selected", "_selected_action": [movement.pk], "post": "yes"})
    assert list(StockMovement.objects.values_list("quantity", flat=True)) == [5]


def test_django_check_and_migrations_are_clean():
    call_command("check")
    # Exits with an error if a model change has no migration.
    call_command("makemigrations", check=True, dry_run=True)
