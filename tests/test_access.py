import pytest

from inventory.models import Product


@pytest.mark.django_db
def test_anonymous_redirected_to_login(client):
    product = Product.objects.create(name="Panadol")
    for url in ("/", "/products/", "/products/add/", f"/products/{product.pk}/edit/"):
        response = client.get(url)
        assert response.status_code == 302, url
        assert response.url.startswith("/login/"), url
