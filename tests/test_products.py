import pytest
from django.contrib.auth import get_user_model

from inventory.models import Product

pytestmark = pytest.mark.django_db


@pytest.fixture
def logged_in(client):
    user = get_user_model().objects.create_user("staff1", password="pw-12345-xyz")
    client.force_login(user)
    return client


def valid_data(**overrides):
    data = {"name": "Panadol", "generic_name": "Paracetamol", "reorder_level": "5", "is_active": "on"}
    data.update(overrides)
    return data


def test_valid_post_creates_product(logged_in):
    response = logged_in.post("/products/add/", valid_data())
    assert response.status_code == 302
    assert Product.objects.count() == 1
    assert Product.objects.get().reorder_level == 5


def test_empty_name_creates_nothing(logged_in):
    response = logged_in.post("/products/add/", valid_data(name=""))
    assert response.status_code == 200
    assert "Name is required" in response.content.decode()
    assert Product.objects.count() == 0


def test_bad_reorder_levels_rejected(logged_in):
    for bad in ("-1", "2.5", "abc"):
        response = logged_in.post("/products/add/", valid_data(reorder_level=bad))
        assert "Reorder level must be a whole number of 0 or more" in response.content.decode()
    assert Product.objects.count() == 0


def test_good_reorder_levels_accepted(logged_in):
    for i, good in enumerate(("0", "25")):
        logged_in.post("/products/add/", valid_data(name=f"P{i}", reorder_level=good))
    assert Product.objects.count() == 2


def test_search_by_brand_and_generic(logged_in):
    Product.objects.create(name="Panadol", generic_name="Paracetamol")
    Product.objects.create(name="Brufen", generic_name="Ibuprofen")
    by_brand = logged_in.get("/products/?q=panad").context["products"]
    by_generic = logged_in.get("/products/?q=ibupro").context["products"]
    assert [p.name for p in by_brand] == ["Panadol"]
    assert [p.name for p in by_generic] == ["Brufen"]


def test_inactive_product_still_listed(logged_in):
    Product.objects.create(name="Old", is_active=False)
    assert "Old" in logged_in.get("/products/").content.decode()


def test_edit_keeps_data(logged_in):
    product = Product.objects.create(name="Panadol", generic_name="Paracetamol", strength="500 mg", reorder_level=3)
    page = logged_in.get(f"/products/{product.pk}/edit/").content.decode()
    assert "Paracetamol" in page and "500 mg" in page
    logged_in.post(f"/products/{product.pk}/edit/", valid_data(name="Panadol Plus", generic_name="Paracetamol", strength="500 mg", reorder_level="9", is_active="on"))
    product.refresh_from_db()
    assert (product.name, product.reorder_level, product.strength) == ("Panadol Plus", 9, "500 mg")
    assert Product.objects.count() == 1


def test_dashboard_shows_total(logged_in):
    Product.objects.create(name="A")
    Product.objects.create(name="B")
    assert logged_in.get("/").context["total_products"] == 2
