from django.contrib import admin

from .models import Batch, Product, StockMovement, Supplier


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "generic_name", "strength", "reorder_level", "is_controlled", "is_active")
    search_fields = ("name", "generic_name")
    list_filter = ("is_active", "is_controlled")

    def has_delete_permission(self, request, obj=None):
        # Products are never deleted; mark them inactive instead.
        return False


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "phone")
    search_fields = ("name",)


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ("product", "batch_number", "expiry_date", "supplier")
    search_fields = ("batch_number", "product__name")
    # Batch identity and expiry are fixed once created. Batches come from Receive only.
    readonly_fields = ("product", "batch_number", "expiry_date", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """Fully read-only: no add, change or delete."""

    list_display = ("created_at", "batch", "type", "quantity", "reference", "created_by")
    list_filter = ("type",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False