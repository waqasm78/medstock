"""Display helpers: search, pages, number format, dashboard lists."""
from django import template
from django.contrib.humanize.templatetags.humanize import intcomma
from django.core.paginator import Paginator
from django.utils import timezone

from ..services import alert_data

register = template.Library()
register.filter("intcomma", intcomma)


def _value(row, path):
    for part in path.split("."):
        row = row.get(part, "") if isinstance(row, dict) else getattr(row, part, "")
    return str(row)


@register.simple_tag(takes_context=True)
def paginate(context, rows, fields=""):
    """25 rows per page. With fields, ?q= filters on them."""
    params = context["request"].GET
    query = params.get("q", "").strip().lower()
    if fields and query:
        rows = [r for r in rows if any(query in _value(r, f).lower() for f in fields.split(","))]
    return Paginator(rows, 25).get_page(params.get("page"))


@register.simple_tag
def alert_lists():
    """First five rows of each alert, for the dashboard."""
    data = alert_data(timezone.localdate())
    return {key: data[key][:5] for key in
            ("low_stock_products", "near_expiry_batches", "expired_batches")}
