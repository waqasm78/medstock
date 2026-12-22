from django import forms
from django.db.models import Sum
from django.db.models.functions import Coalesce

from .models import Batch


class BatchChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, b):
        return f"{b.product.name} / {b.batch_number} (exp {b.expiry_date}, stock {b.stock})"


def batches_with_stock():
    return (Batch.objects.select_related("product")
            .annotate(stock=Coalesce(Sum("movements__quantity"), 0))
            .order_by("product__name", "expiry_date", "created_at"))


class _BatchForm(forms.Form):
    batch = BatchChoiceField(queryset=Batch.objects.none())
    only_in_stock = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        rows = batches_with_stock()
        if self.only_in_stock:
            rows = rows.filter(stock__gt=0)
        self.fields["batch"].queryset = rows


# Not "required" below: blank values must reach logic.py for the exact messages.
class AdjustForm(_BatchForm):
    only_in_stock = False
    change = forms.CharField(required=False, label="Change (+ adds, - removes)")
    reason = forms.CharField(max_length=255, required=False)
    reference = forms.CharField(max_length=100, required=False)


class WriteOffForm(_BatchForm):
    quantity = forms.CharField(required=False)
    reason = forms.CharField(max_length=255, required=False)
    reference = forms.CharField(max_length=100, required=False)


class ReturnForm(_BatchForm):
    quantity = forms.CharField(required=False)
    reference = forms.CharField(max_length=100, required=False, label="Reference (return note)")
    reason = forms.CharField(max_length=255, required=False, label="Reason (optional)")
