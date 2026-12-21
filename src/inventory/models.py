from django.conf import settings
from django.db import models


class ImmutableLedgerError(Exception):
    """Raised on any attempt to edit or delete a StockMovement."""


class Product(models.Model):
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)
    strength = models.CharField(max_length=100, blank=True)
    dosage_form = models.CharField(max_length=100, blank=True)
    pack_size = models.CharField(max_length=100, blank=True)
    manufacturer = models.CharField(max_length=200, blank=True)
    reorder_level = models.PositiveIntegerField(default=0)
    is_controlled = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Batch(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="batches")
    batch_number = models.CharField(max_length=100)
    expiry_date = models.DateField()
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)  # Owner-only visibility
    mrp = models.DecimalField(max_digits=10, decimal_places=2)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, null=True, blank=True, related_name="batches"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("product", "batch_number")]
        ordering = ["expiry_date", "created_at"]

    def __str__(self):
        return f"{self.product} / {self.batch_number}"


class LedgerQuerySet(models.QuerySet):
    """Blocks bulk changes so the shell cannot bypass the immutable ledger."""

    def update(self, **kwargs):
        raise ImmutableLedgerError("Stock movements cannot be edited.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ImmutableLedgerError("Stock movements cannot be edited.")

    def delete(self):
        raise ImmutableLedgerError("Stock movements cannot be deleted.")


class StockMovement(models.Model):
    RECEIPT = "RECEIPT"
    ISSUE = "ISSUE"
    WRITE_OFF = "WRITE_OFF"
    ADJUSTMENT = "ADJUSTMENT"
    RETURN_TO_SUPPLIER = "RETURN_TO_SUPPLIER"
    TYPE_CHOICES = [
        (RECEIPT, "Receipt"),
        (ISSUE, "Issue"),
        (WRITE_OFF, "Write-off"),
        (ADJUSTMENT, "Adjustment"),
        (RETURN_TO_SUPPLIER, "Return to supplier"),
    ]

    batch = models.ForeignKey(Batch, on_delete=models.PROTECT, related_name="movements")
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    quantity = models.IntegerField()  # + in, - out, never 0
    reference = models.CharField(max_length=100, blank=True)
    reason = models.CharField(max_length=255, blank=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="stock_movements"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = LedgerQuerySet.as_manager()

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.type} {self.quantity:+d} {self.batch}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ImmutableLedgerError("Stock movements cannot be edited.")
        if self.quantity == 0:
            raise ValueError("Movement quantity can never be zero.")
        if self.type == self.RECEIPT and self.quantity < 0:
            raise ValueError("A RECEIPT must be positive.")
        if self.type in (self.ISSUE, self.WRITE_OFF, self.RETURN_TO_SUPPLIER) and self.quantity > 0:
            raise ValueError(f"A {self.type} must be negative.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ImmutableLedgerError("Stock movements cannot be deleted.")
