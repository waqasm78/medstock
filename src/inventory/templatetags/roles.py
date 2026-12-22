from django import template

from ..permissions import is_owner

register = template.Library()
register.filter("is_owner", is_owner)
