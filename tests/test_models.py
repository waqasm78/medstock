from datetime import date, timedelta

import pytest
from django.db import IntegrityError

from inventory.models import Batch, ImmutableLedgerError, Product, StockMovement

pytestmark = pytest.mark.django_db


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user("owner1", password="x")


@pytest.fixture
def batch():
    product = Product.objects.create(name="Panadol")
    return Batch.objects.create(
        product=product, batch_number="A1",
        expiry_date=date.today() + timedelta(days=200),
        purchase_price="10.00", mrp="15.00",
    )


@pytest.fixture
def movement(batch, user):
    return StockMovement.objects.create(
        batch=batch, type=StockMovement.RECEIPT, quantity=10, created_by=user
    )


def test_movement_edit_raises(movement):
    movement.quantity = 99
    with pytest.raises(ImmutableLedgerError):
        movement.save()


def test_movement_delete_raises(movement):
    with pytest.raises(ImmutableLedgerError):
        movement.delete()


def test_queryset_update_raises(movement):
    with pytest.raises(ImmutableLedgerError):
        StockMovement.objects.all().update(quantity=1)


def test_queryset_delete_raises(movement):
    with pytest.raises(ImmutableLedgerError):
        StockMovement.objects.all().delete()


def test_queryset_bulk_update_raises(movement):
    with pytest.raises(ImmutableLedgerError):
        StockMovement.objects.bulk_update([movement], ["quantity"])


def test_movement_still_unchanged_after_attempts(movement):
    with pytest.raises(ImmutableLedgerError):
        StockMovement.objects.all().update(quantity=1)
    movement.refresh_from_db()
    assert movement.quantity == 10


def test_duplicate_product_batch_rejected(batch):
    with pytest.raises(IntegrityError):
        Batch.objects.create(
            product=batch.product, batch_number="A1",
            expiry_date=date.today() + timedelta(days=300),
            purchase_price="1.00", mrp="2.00",
        )


def test_zero_quantity_rejected(batch, user):
    with pytest.raises(ValueError):
        StockMovement.objects.create(
            batch=batch, type=StockMovement.ADJUSTMENT, quantity=0, created_by=user
        )
