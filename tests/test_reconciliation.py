"""Stock shown by the app must always equal the sum of the ledger."""
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from inventory.csv_services import batch_rows
from inventory.models import Batch, Product, StockMovement
from inventory.owner_forms import batches_with_stock
from inventory.owner_services import StockError, adjust_stock, return_to_supplier, write_off_stock
from inventory.services import (
    IssueError, alert_data, batch_stock, issue_stock, product_stock, receive_stock,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def owner(django_user_model):
    return django_user_model.objects.create_superuser("boss", password="x")


@pytest.fixture
def ledger(owner):
    """Every movement type, plus rejected operations that must change nothing."""
    today = timezone.localdate()
    alpha = Product.objects.create(name="Alpha", reorder_level=5)
    beta = Product.objects.create(name="Beta", reorder_level=0)
    gamma = Product.objects.create(name="Gamma", reorder_level=10)

    def receive(product, number, days, qty, received_on=today):
        return receive_stock(owner, product, number, today + timedelta(days=days), qty,
                             "10.00", "15.00", None, "BILL", received_on).batch

    a1 = receive(alpha, "A1", 30, 10)
    a2 = receive(alpha, "A2", 200, 20)
    b1 = receive(beta, "B1", 10, 8)
    # Received a month ago, expired yesterday.
    old = receive(beta, "OLD", -1, 6, today - timedelta(days=30))
    g1 = receive(gamma, "G1", 91, 4)
    g2 = receive(gamma, "G2", 90, 1)

    issue_stock(owner, alpha, 12, "S1", today)            # A1 -10, A2 -2
    return_to_supplier(owner, a2, 3, "RET-1")             # A2 -3
    adjust_stock(owner, a2, -1, "count")                  # A2 -1
    adjust_stock(owner, a2, 2, "count")                   # A2 +2
    issue_stock(owner, beta, 3, "S2", today)              # B1 -3
    write_off_stock(owner, old, 4, "expired")             # OLD -4
    adjust_stock(owner, b1, -5, "damaged")                # B1 -5

    before = StockMovement.objects.count()
    with pytest.raises(IssueError):
        issue_stock(owner, alpha, 999, "", today)
    with pytest.raises(StockError):
        adjust_stock(owner, a2, -999, "x")
    with pytest.raises(StockError):
        write_off_stock(owner, g1, 5, "x")
    with pytest.raises(StockError):
        return_to_supplier(owner, a1, 1)
    assert StockMovement.objects.count() == before

    return {
        "products": {"Alpha": alpha, "Beta": beta, "Gamma": gamma},
        "expected": {a1.pk: 0, a2.pk: 16, b1.pk: 0, old.pk: 2, g1.pk: 4, g2.pk: 1},
    }


def ledger_sum(batch_id):
    return sum(StockMovement.objects.filter(batch_id=batch_id).values_list("quantity", flat=True))


def test_all_movement_types_are_present(ledger):
    types = set(StockMovement.objects.values_list("type", flat=True))
    assert types == {value for value, _ in StockMovement.TYPE_CHOICES}


def test_every_batch_stock_equals_ledger(client, owner, ledger):
    client.force_login(owner)
    annotated = {b.pk: b.stock for b in batches_with_stock()}
    exported = {(row[0], row[1]): row[3] for row in list(batch_rows())[1:]}
    assert Batch.objects.count() == len(ledger["expected"])

    for batch in Batch.objects.select_related("product"):
        total = ledger_sum(batch.pk)
        page = client.get(reverse("batch_detail", args=[batch.pk]))
        assert total == ledger["expected"][batch.pk], batch
        assert total >= 0, batch
        assert batch_stock(batch) == total, batch
        assert annotated[batch.pk] == total, batch
        assert exported[(batch.product.name, batch.batch_number)] == total, batch
        assert page.context["batch"]["stock"] == total, batch


def test_product_totals(ledger):
    summary = product_stock(timezone.localdate())
    products = ledger["products"]
    assert summary[products["Alpha"].pk] == {"available": 16, "expired": 0}
    assert summary[products["Beta"].pk] == {"available": 0, "expired": 2}
    assert summary[products["Gamma"].pk] == {"available": 5, "expired": 0}


def test_dashboard_counts_equal_alert_pages(client, owner, ledger):
    client.force_login(owner)
    dashboard = client.get(reverse("dashboard")).context
    data = alert_data(timezone.localdate())
    pages = [
        ("low_stock_count", "alerts_low_stock", "low_stock_products", 2),
        ("near_expiry_count", "alerts_near_expiry", "near_expiry_batches", 1),
        ("expired_count", "alerts_expired", "expired_batches", 1),
    ]
    for count_key, url_name, data_key, expected in pages:
        rows = client.get(reverse(url_name)).context["rows"]
        assert dashboard[count_key] == len(rows) == len(data[data_key]) == expected, url_name
    assert dashboard["total_products"] == 3
