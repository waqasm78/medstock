from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement
from inventory.services import batch_stock

pytestmark = pytest.mark.django_db


def days(n):
    return timezone.localdate() + timedelta(days=n)


@pytest.fixture
def staff(django_user_model):
    return django_user_model.objects.create_user("staff1", password="x")


@pytest.fixture
def owner(django_user_model):
    user = django_user_model.objects.create_user("owner1", password="x")
    user.groups.add(Group.objects.get_or_create(name="Owner")[0])
    return user


@pytest.fixture
def product():
    return Product.objects.create(name="Panadol")


def make_batch(product, number, expiry_days, qty, user):
    b = Batch.objects.create(
        product=product, batch_number=number, expiry_date=days(expiry_days),
        purchase_price="10.00", mrp="15.00",
    )
    if qty:
        StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=qty, created_by=user)
    return b


def issue(client, product, quantity, reference="BILL-9"):
    return client.post(reverse("issue"), {"product": product.pk, "quantity": quantity, "reference": reference})


def issues():
    return StockMovement.objects.filter(type=StockMovement.ISSUE)


def test_prd_example_through_view(client, staff, product):
    mar = make_batch(product, "MAR", 90, 5, staff)
    jan = make_batch(product, "JAN", 30, 3, staff)
    feb = make_batch(product, "FEB", 60, 4, staff)
    client.force_login(staff)
    r = issue(client, product, "6")
    assert r.status_code == 302
    assert sorted(m.quantity for m in issues()) == [-3, -3]
    assert {m.batch_id for m in issues()} == {jan.id, feb.id}
    assert (batch_stock(jan), batch_stock(feb), batch_stock(mar)) == (0, 1, 5)


def test_movements_record_user_and_reference(client, staff, product):
    make_batch(product, "A", 30, 5, staff)
    client.force_login(staff)
    issue(client, product, "2", reference="BILL-77")
    m = issues().get()
    assert (m.created_by, m.reference, m.quantity) == (staff, "BILL-77", -2)


def test_same_expiry_earlier_created_first(client, staff, product):
    first = make_batch(product, "FIRST", 30, 5, staff)
    second = make_batch(product, "SECOND", 30, 5, staff)
    Batch.objects.filter(pk=first.pk).update(created_at=timezone.now() - timedelta(hours=1))
    client.force_login(staff)
    issue(client, product, "3")
    assert issues().get().batch_id == first.id


def test_expired_batch_ignored(client, staff, product):
    expired = make_batch(product, "OLD", -1, 50, staff)
    ok = make_batch(product, "OK", 30, 5, staff)
    client.force_login(staff)
    issue(client, product, "5")
    assert issues().get().batch_id == ok.id
    assert batch_stock(expired) == 50


def test_expiry_today_is_allocated(client, staff, product):
    today_batch = make_batch(product, "TODAY", 0, 4, staff)
    client.force_login(staff)
    issue(client, product, "4")
    assert issues().get().batch_id == today_batch.id


def test_insufficient_stock_creates_zero_movements(client, staff, product):
    make_batch(product, "A", 30, 5, staff)
    make_batch(product, "OLD", -1, 100, staff)  # expired stock does not count
    client.force_login(staff)
    before = StockMovement.objects.count()
    r = issue(client, product, "6")
    assert b"Not enough stock" in r.content
    assert StockMovement.objects.count() == before


def test_exact_fit_leaves_zero(client, staff, product):
    b = make_batch(product, "A", 30, 5, staff)
    client.force_login(staff)
    assert issue(client, product, "5").status_code == 302
    assert batch_stock(b) == 0


@pytest.mark.parametrize("bad", ["0", "-1", "2.5", ""])
def test_bad_quantity_message(client, staff, product, bad):
    make_batch(product, "A", 30, 5, staff)
    client.force_login(staff)
    r = issue(client, product, bad)
    assert b"Quantity must be a whole number of 1 or more" in r.content
    assert issues().count() == 0


def test_rollback_when_a_later_movement_fails(client, staff, product, monkeypatch):
    make_batch(product, "JAN", 30, 3, staff)
    make_batch(product, "FEB", 60, 4, staff)
    real_create = StockMovement.objects.create
    calls = {"n": 0}

    def flaky(**kwargs):
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("simulated failure on second movement")
        return real_create(**kwargs)

    monkeypatch.setattr(StockMovement.objects, "create", flaky)
    client.force_login(staff)
    client.raise_request_exception = False
    r = issue(client, product, "5")
    assert r.status_code == 500
    assert issues().count() == 0


def test_staff_blocked_on_controlled_product(client, staff):
    p = Product.objects.create(name="Controlled", is_controlled=True)
    make_batch(p, "A", 30, 5, staff)
    client.force_login(staff)
    r = issue(client, p, "1")
    assert b"Only the Owner can issue controlled products" in r.content
    assert issues().count() == 0


def test_owner_allowed_on_controlled_product(client, owner):
    p = Product.objects.create(name="Controlled", is_controlled=True)
    make_batch(p, "A", 30, 5, owner)
    client.force_login(owner)
    assert issue(client, p, "1").status_code == 302
    assert issues().count() == 1


def test_inactive_product_not_selectable(client, staff):
    inactive = Product.objects.create(name="Old", is_active=False)
    client.force_login(staff)
    r = client.get(reverse("issue"))
    assert inactive not in r.context["form"].fields["product"].queryset
    issue(client, inactive, "1")
    assert issues().count() == 0


def test_anonymous_redirected_to_login(client):
    r = client.get(reverse("issue"))
    assert r.status_code == 302
    assert r.url.startswith(reverse("login"))
    assert client.post(reverse("issue"), {}).status_code == 302


def test_nav_has_issue_link(client, staff):
    client.force_login(staff)
    assert f'href="{reverse("issue")}"'.encode() in client.get(reverse("dashboard")).content
