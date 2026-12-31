import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_login_page_has_no_sidebar(client):
    assert 'id="sidebar"' not in client.get(reverse("login")).content.decode()


def test_sidebar_hides_owner_links_from_staff(client, django_user_model):
    client.force_login(django_user_model.objects.create_user("staff1", password="x"))
    html = client.get(reverse("dashboard")).content.decode()
    assert 'id="sidebar"' in html
    for name in ("adjust", "write_off", "return_to_supplier", "csv_tools"):
        assert f'href="{reverse(name)}"' not in html


def test_owner_sees_owner_links(client, django_user_model):
    client.force_login(django_user_model.objects.create_superuser("boss", password="x"))
    html = client.get(reverse("dashboard")).content.decode()
    assert f'href="{reverse("csv_tools")}"' in html


def test_supplier_pages_and_search(client, django_user_model):
    from inventory.models import Supplier

    for n in range(30):
        Supplier.objects.create(name=f"Supplier {n:02d}")
    client.force_login(django_user_model.objects.create_user("staff1", password="x"))
    url = reverse("supplier_list")
    def rows(query=""):
        return client.get(url + query).content.decode().count("<td>Supplier ")

    assert (rows(), rows("?page=2"), rows("?q=supplier 07")) == (25, 5, 1)
