"""Role helpers. May import Django (unlike logic.py)."""


def is_owner(user):
    """Owner = superuser or member of the 'Owner' group."""
    if not getattr(user, "is_authenticated", False):
        return False
    return user.is_superuser or user.groups.filter(name="Owner").exists()
