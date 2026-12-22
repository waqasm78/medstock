"""Role helpers. May import Django (unlike logic.py)."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def is_owner(user):
    """Owner = superuser or member of the 'Owner' group."""
    if not getattr(user, "is_authenticated", False):
        return False
    return user.is_superuser or user.groups.filter(name="Owner").exists()


def owner_required(view):
    """Anonymous -> login page. Logged-in non-Owner -> HTTP 403."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_owner(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper
