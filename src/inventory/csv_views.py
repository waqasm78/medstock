"""Owner-only CSV export and opening-stock import."""
import csv

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import csv_services
from .csv_forms import UploadForm
from .permissions import owner_required


def _page(request, form, errors=()):
    return render(request, "inventory/csv_tools.html", {"form": form, "errors": errors})


def _download(name, rows):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    filename = f"{name}-{timezone.localdate().isoformat()}.csv"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.write("\ufeff")  # so Excel reads UTF-8
    csv.writer(response).writerows(rows)
    return response


@owner_required
def csv_tools(request):
    return _page(request, UploadForm())


@owner_required
@require_POST
def csv_import(request):
    form = UploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return _page(request, form)
    try:
        count = csv_services.import_opening_stock(
            request.user, form.cleaned_data["file"], timezone.localdate())
    except csv_services.ImportRejected as exc:
        return _page(request, UploadForm(), exc.errors)
    messages.success(request, f"Imported {count} rows.")
    return redirect("csv_tools")


@owner_required
def export_products(request):
    return _download("products", csv_services.product_rows())


@owner_required
def export_batches(request):
    return _download("batches", csv_services.batch_rows())


@owner_required
def export_movements(request):
    return _download("movements", csv_services.movement_rows())
