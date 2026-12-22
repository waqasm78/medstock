"""Owner corrections, movement history and batch detail."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from . import owner_services
from .models import Batch, Product, StockMovement
from .owner_forms import AdjustForm, ReturnForm, WriteOffForm
from .permissions import is_owner, owner_required
from .services import batch_stock


def _stock_action(request, form_class, service, template, url_name, done):
    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            service(request.user, **form.cleaned_data)
        except owner_services.StockError as exc:
            for message in exc.messages:
                form.add_error(None, message)
        else:
            messages.success(request, done)
            return redirect(url_name)
    return render(request, template, {"form": form})


@owner_required
def adjust(request):
    return _stock_action(request, AdjustForm, owner_services.adjust_stock,
                         "inventory/adjust.html", "adjust", "Stock adjusted.")


@owner_required
def write_off(request):
    return _stock_action(request, WriteOffForm, owner_services.write_off_stock,
                         "inventory/write_off.html", "write_off", "Stock written off.")


@owner_required
def return_to_supplier(request):
    return _stock_action(request, ReturnForm, owner_services.return_to_supplier,
                         "inventory/return_to_supplier.html", "return_to_supplier",
                         "Return recorded.")


def _rows(movements):
    """Plain dicts, so no purchase price ever reaches the template."""
    labels = dict(StockMovement.TYPE_CHOICES)
    rows = list(movements.order_by("-created_at", "-id").values(
        "created_at", "type", "quantity", "reference", "reason", "batch_id",
        "batch__batch_number", "batch__product__name", "created_by__username"))
    for row in rows:
        row["type_label"] = labels[row["type"]]
    return rows


@login_required
def movement_history(request):
    product = request.GET.get("product", "")
    batch = request.GET.get("batch", "")
    movements = StockMovement.objects.all()
    batches = Batch.objects.order_by("product__name", "batch_number")
    if product.isdecimal():
        movements = movements.filter(batch__product_id=product)
        batches = batches.filter(product_id=product)
    if batch.isdecimal():
        movements = movements.filter(batch_id=batch)
    return render(request, "inventory/movement_history.html", {
        "rows": _rows(movements),
        "products": Product.objects.order_by("name"),
        "batches": batches.values("id", "batch_number", "product__name"),
        "product": product,
        "batch": batch,
    })


@login_required
def batch_detail(request, pk):
    obj = get_object_or_404(Batch.objects.select_related("product", "supplier"), pk=pk)
    info = {
        "product": obj.product.name, "batch_number": obj.batch_number,
        "expiry_date": obj.expiry_date, "mrp": obj.mrp,
        "supplier": obj.supplier.name if obj.supplier else "",
        "stock": batch_stock(obj),
    }
    owner = is_owner(request.user)
    if owner:
        info["purchase_price"] = obj.purchase_price
    return render(request, "inventory/batch_detail.html", {
        "batch": info, "show_price": owner, "rows": _rows(obj.movements.all())})
