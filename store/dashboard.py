from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProductForm
from .models import Order, Product

staff_only = staff_member_required(login_url="login")


@staff_only
def overview(request):
    orders = Order.objects.all()
    context = {
        "order_count": orders.count(),
        "revenue": orders.aggregate(total=Sum("total"))["total"] or 0,
        "low_count": Product.objects.filter(stock__range=(1, 5)).count(),
        "out_count": Product.objects.filter(stock=0).count(),
        "needs": Product.objects.filter(stock__lte=5).order_by("stock", "name"),
        "recent": orders.order_by("-created")[:5],
    }
    return render(request, "store/dashboard/overview.html", context)


@staff_only
def orders(request):
    return render(request, "store/dashboard/orders.html",
                  {"orders": Order.objects.order_by("-created")})


@staff_only
def products(request):
    return render(request, "store/dashboard/products.html",
                  {"products": Product.objects.order_by("stock", "name")})


@staff_only
def product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Product saved.")
        return redirect("dash_products")
    return render(request, "store/dashboard/product_form.html",
                  {"form": form, "product": product})


@staff_only
@require_POST
def restock(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get("quantity", 0))
    except ValueError:
        qty = 0
    if 1 <= qty <= 1000:
        product.stock += qty
        product.save()
        messages.success(request, f"Added {qty} to {product.name}. Stock is now {product.stock}.")
    else:
        messages.error(request, "Enter a quantity between 1 and 1000.")
    return redirect("dash_products")