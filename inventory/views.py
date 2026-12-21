from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm
from .models import Product


@login_required
def dashboard(request):
    return render(request, "inventory/dashboard.html", {"total_products": Product.objects.count()})


@login_required
def product_list(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(generic_name__icontains=query))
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
