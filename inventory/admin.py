from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "generic_name", "strength", "reorder_level", "is_controlled", "is_active")
    search_fields = ("name", "generic_name")
    list_filter = ("is_active", "is_controlled")

    def has_delete_permission(self, request, obj=None):
        # Products are never deleted; mark them inactive instead.
        return False
