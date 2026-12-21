from django import forms

from .logic import validate_product
from .models import Product, Supplier


class ProductForm(forms.Form):
    """Plain form so validate_product() messages are shown without rewording."""

    name = forms.CharField(label="Brand name", required=False)
    generic_name = forms.CharField(required=False)
    strength = forms.CharField(required=False)
    dosage_form = forms.CharField(required=False)
    pack_size = forms.CharField(required=False)
    manufacturer = forms.CharField(required=False)
    reorder_level = forms.CharField(label="Reorder level", required=False, initial="0")
    is_controlled = forms.BooleanField(label="Controlled drug", required=False)
    is_active = forms.BooleanField(label="Active", required=False, initial=True)

    @classmethod
    def from_instance(cls, product, data=None):
        initial = {
            "name": product.name,
            "generic_name": product.generic_name,
            "strength": product.strength,
            "dosage_form": product.dosage_form,
            "pack_size": product.pack_size,
            "manufacturer": product.manufacturer,
            "reorder_level": str(product.reorder_level),
            "is_controlled": product.is_controlled,
            "is_active": product.is_active,
        }
        return cls(data, initial=initial)

    def clean(self):
        cleaned = super().clean()
        if self.errors:  # e.g. over-long text; do not add misleading messages
            return cleaned
        errors = validate_product(cleaned.get("name"), cleaned.get("reorder_level"))
        if errors:
            raise forms.ValidationError(errors)
        return cleaned

    def save(self, instance=None):
        data = self.cleaned_data
        product = instance or Product()
        product.name = data["name"].strip()
        product.generic_name = data["generic_name"]
        product.strength = data["strength"]
        product.dosage_form = data["dosage_form"]
        product.pack_size = data["pack_size"]
        product.manufacturer = data["manufacturer"]
        product.reorder_level = int(data["reorder_level"].strip())
        product.is_controlled = data["is_controlled"]
        product.is_active = data["is_active"]
        product.save()
        return product


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "phone", "notes"]


class ReceiveForm(forms.Form):
    # batch_number, expiry_date and quantity are deliberately NOT "required" here:
    # blank values must reach validate_receipt() so the exact PRD messages are shown.
    product = forms.ModelChoiceField(queryset=Product.objects.none())
    supplier = forms.ModelChoiceField(queryset=Supplier.objects.none(), required=False)
    batch_number = forms.CharField(max_length=100, required=False)
    expiry_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    quantity = forms.CharField(required=False)
    purchase_price = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    mrp = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0, label="MRP")
    reference = forms.CharField(max_length=100, required=False, label="Reference (bill number)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Inactive products are never offered.
        self.fields["product"].queryset = Product.objects.filter(is_active=True).order_by("name")
        self.fields["supplier"].queryset = Supplier.objects.order_by("name")


class IssueForm(forms.Form):
    # quantity is deliberately NOT "required": blank must reach validate_issue()
    # so the exact PRD message is shown.
    product = forms.ModelChoiceField(queryset=Product.objects.none())
    quantity = forms.CharField(required=False)
    reference = forms.CharField(max_length=100, required=False, label="Reference (bill number)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Inactive products are never offered.
        self.fields["product"].queryset = Product.objects.filter(is_active=True).order_by("name")
