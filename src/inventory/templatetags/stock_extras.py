"""Badge helper. The rules themselves stay in logic.py."""
from django import template
from django.utils import timezone

from ..logic import is_expired, is_near_expiry

register = template.Library()


@register.filter
def expiry_status(expiry_date):
    today = timezone.localdate()
    if is_expired(expiry_date, today):
        return "expired"
    if is_near_expiry(expiry_date, today):
        return "near"
    return ""
