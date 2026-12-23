import csv
import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from inventory.models import Batch, Product, StockMovement

pytestmark = pytest.mark.django_db
EXPORTS = ["export_products", "export_batches", "export_movements"]
GOOD = ("product_name,batch_number,expiry_date,quantity,purchase_price,mrp\n"
        "=Alpha,B1,2099-01-01,5,1.00,2.00\n=Alpha,B2,2099-01-01,7,1.00,2.00\n")


@pytest.fixture
def owner(client, django_user_model):
    Product.objects.create(name="=Alpha")
    user = django_user_model.objects.create_superuser("boss", password="x")
    client.force_login(user)
    return user


def upload(client, text):
    return client.post(reverse("csv_import"), {"file": SimpleUploadedFile("s.csv", text.encode("utf-8-sig"))})


def rows(client, name):
    response = client.get(reverse(name))
    return list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))


@pytest.mark.parametrize("name", EXPORTS + ["csv_tools", "csv_import"])
def test_staff_403_anonymous_redirect(client, django_user_model, name):
    assert client.post(reverse(name)).status_code == 302
    client.force_login(django_user_model.objects.create_user("staff1", password="x"))
    assert client.post(reverse(name)).status_code == 403


def test_good_import_then_reimport_rejected(client, owner):
    assert upload(client, GOOD).status_code == 302
    assert Batch.objects.count() == 2
    assert {(m.type, m.reference, m.created_by) for m in StockMovement.objects.all()} == {
        ("RECEIPT", "OPENING", owner)}
    assert "Batch already exists" in upload(client, GOOD).content.decode()
    assert StockMovement.objects.count() == 2


def test_one_bad_row_imports_nothing(client, owner):
    page = upload(client, GOOD.replace("B2,2099", "B2,2000")).content.decode()
    assert "Row 2: Expiry date must be in the future" in page
    assert Batch.objects.count() == 0 and StockMovement.objects.count() == 0


def test_exports(client, owner):
    upload(client, GOOD)
    assert len(rows(client, "export_movements")) == 3
    assert len(rows(client, "export_batches")) == 3
    assert rows(client, "export_products")[1][0] == "'=Alpha"
