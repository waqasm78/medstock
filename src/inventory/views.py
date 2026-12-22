from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import IssueForm, ProductForm, ReceiveForm, SupplierForm
from .models import Product, Supplier
from .services import IssueError, ReceiptError, alert_data, issue_stock, product_stock, receive_stock


@login_required
def dashboard(request):
    data = alert_data(timezone.localdate())
    return render(request, "inventory/dashboard.html", {
        "total_products": data["total_products"],
        "low_stock_count": len(data["low_stock_products"]),
        "near_expiry_count": len(data["near_expiry_batches"]),
        "expired_count": len(data["expired_batches"]),
    })


@login_required
def alerts_low_stock(request):
    data = alert_data(timezone.localdate())
    return render(request, "inventory/alerts_low_stock.html", {"rows": data["low_stock_products"]})


@login_required
def alerts_near_expiry(request):
    data = alert_data(timezone.localdate())
    return render(request, "inventory/alerts_near_expiry.html", {"rows": data["near_expiry_batches"]})


@login_required
def alerts_expired(request):
    data = alert_data(timezone.localdate())
    return render(request, "inventory/alerts_expired.html", {"rows": data["expired_batches"]})


@login_required
def product_list(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(generic_name__icontains=query))
    products = list(products)
    summary = product_stock(timezone.localdate())
    for p in products:
        s = summary.get(p.id, {})
        p.available = s.get("available", 0)
        p.expired_qty = s.get("expired", 0)
    return render(request, "inventory/product_list.html", {"products": products, "query": query})


@login_required
def product_add(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Add product"})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm.from_instance(product, request.POST)
        if form.is_valid():
            form.save(instance=product)
            return redirect("product_list")
    else:
        form = ProductForm.from_instance(product)
    return render(request, "inventory/product_form.html", {"form": form, "title": "Edit product"})


@login_required
def supplier_list(request):
    return render(request, "inventory/supplier_list.html",
                  {"suppliers": Supplier.objects.order_by("name")})


@login_required
def supplier_add(request):
    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("supplier_list")
    return render(request, "inventory/supplier_form.html", {"form": form})


@login_required
def receive(request):
    if request.method == "POST":
        form = ReceiveForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                receive_stock(
                    user=request.user,
                    product=d["product"],
                    batch_number=d["batch_number"],
                    expiry_date=d["expiry_date"],
                    quantity=d["quantity"],
                    purchase_price=d["purchase_price"],
                    mrp=d["mrp"],
                    supplier=d["supplier"],
                    reference=d["reference"],
                    today=timezone.localdate(),  # local date (Asia/Karachi), not UTC
                )
            except ReceiptError as exc:
                for message in exc.messages:
                    form.add_error(None, message)  # shown exactly as returned
            else:
                messages.success(request, "Stock received.")
                return redirect("receive")
    else:
        form = ReceiveForm()
    return render(request, "inventory/receive.html", {"form": form})


@login_required
def issue(request):
    if request.method == "POST":
        form = IssueForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                issue_stock(
                    user=request.user,
                    product=d["product"],
                    quantity=d["quantity"],
                    reference=d["reference"],
                    today=timezone.localdate(),  # local date (Asia/Karachi), not UTC
                )
            except IssueError as exc:
                for message in exc.messages:
                    form.add_error(None, message)  # shown exactly as returned
            else:
                messages.success(request, "Stock issued.")
                return redirect("issue")
    else:
        form = IssueForm()
    return render(request, "inventory/issue.html", {"form": form})
