from datetime import date, timedelta
import pytest
from django.urls import reverse
from django.utils import timezone

from inventory.models import Batch, Product, StockMovement
from inventory.services import alert_data
from inventory.logic import available_quantity, is_low_stock, is_near_expiry

TODAY = date(2026, 12, 22)
pytestmark = pytest.mark.django_db


def days(n):
    return timezone.localdate() + timedelta(days=n)


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user("staff1", password="x")


def make_batch(product, number, expiry_days, qty, user):
    b = Batch.objects.create(product=product, batch_number=number, expiry_date=days(expiry_days),
                             purchase_price="123.45", mrp="150.00")
    if qty:
        StockMovement.objects.create(batch=b, type=StockMovement.RECEIPT, quantity=qty, created_by=user)
    return b


@pytest.fixture
def scenario(user):
    p = Product.objects.create(name="Panadol", reorder_level=0)
    for number, offset, qty in [("B-EXP", -1, 5), ("B-TODAY", 0, 5), ("B-D90", 90, 5),
                                ("B-D91", 91, 5), ("B-ZERO", 30, 0), ("B-ZEXP", -5, 0)]:
        make_batch(p, number, offset, qty, user)
    return p


def page(client, name):
    return client.get(reverse(name)).content.decode()


def test_batches_land_on_correct_pages(client, user, scenario):
    client.force_login(user)
    near, expired = page(client, "alerts_near_expiry"), page(client, "alerts_expired")
    assert "B-TODAY" in near and "B-D90" in near
    assert "B-D91" not in near and "B-EXP" not in near and "B-ZERO" not in near
    assert "B-EXP" in expired
    for n in ("B-TODAY", "B-D90", "B-D91", "B-ZERO", "B-ZEXP"):
        assert n not in expired


def test_dashboard_counts_match_pages(client, user, scenario):
    client.force_login(user)
    ctx = client.get(reverse("dashboard")).context
    data = alert_data(timezone.localdate())
    assert ctx["near_expiry_count"] == len(data["near_expiry_batches"]) == 2
    assert ctx["expired_count"] == len(data["expired_batches"]) == 1
    assert ctx["low_stock_count"] == len(data["low_stock_products"])
    assert ctx["total_products"] == 1
    for url_name, count in [("alerts_near_expiry", 2), ("alerts_expired", 1)]:
        assert len(client.get(reverse(url_name)).context["rows"]) == count


def test_expired_stock_does_not_count_as_available(client, user):
    p = Product.objects.create(name="OnlyExpired", reorder_level=3)
    make_batch(p, "OLD", -2, 50, user)
    client.force_login(user)
    assert [r["product"] for r in alert_data(timezone.localdate())["low_stock_products"]] == [p]


@pytest.mark.parametrize("qty,expect_low", [(5, True), (4, True), (6, False)])
def test_low_stock_equal_below_above(client, user, qty, expect_low):
    p = Product.objects.create(name="P", reorder_level=5)
    make_batch(p, "A", 200, qty, user)
    found = [r["product"] for r in alert_data(timezone.localdate())["low_stock_products"]]
    assert (p in found) is expect_low


def test_inactive_product_never_low_stock(user):
    Product.objects.create(name="Gone", reorder_level=10, is_active=False)
    assert alert_data(timezone.localdate())["low_stock_products"] == []


@pytest.mark.parametrize("name", ["dashboard", "alerts_low_stock", "alerts_near_expiry", "alerts_expired"])
def test_anonymous_redirected(client, name):
    r = client.get(reverse(name))
    assert r.status_code == 302 and r.url.startswith(reverse("login"))


def test_no_purchase_price_on_alert_pages(client, user, scenario):
    client.force_login(user)
    for name in ("alerts_low_stock", "alerts_near_expiry", "alerts_expired", "dashboard"):
        assert "123.45" not in page(client, name)



def d(n):
    return TODAY + timedelta(days=n)


@pytest.mark.parametrize("days,expected", [(0, True), (89, True), (90, True), (91, False), (-1, False)])
def test_near_expiry_boundaries(days, expected):
    assert is_near_expiry(d(days), TODAY) is expected


def test_available_ignores_expired_includes_today():
    batches = [
        {"expiry_date": d(-1), "quantity": 50},
        {"expiry_date": d(0), "quantity": 4},
        {"expiry_date": d(30), "quantity": 6},
    ]
    assert available_quantity(batches, TODAY) == 10


def test_available_empty_is_zero():
    assert available_quantity([], TODAY) == 0


@pytest.mark.parametrize("avail,level,expected", [(5, 5, True), (4, 5, True), (6, 5, False), (0, 0, True)])
def test_is_low_stock(avail, level, expected):
    assert is_low_stock(avail, level) is expected