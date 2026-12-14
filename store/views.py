from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from . import cart
from .forms import CheckoutForm
from .models import Product

def home(request):
    category = request.GET.get("category")
    products = Product.objects.all()
    if category:
        products = products.filter(category=category)
    return render(request, "store/home.html", {"products": products})

def detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/detail.html", {"product": product})

@require_POST
@require_POST
def add_to_cart(request, pk):
    get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    cart.add(request, pk, max(1, min(qty, 20)))
    return redirect("cart")

@require_POST
def remove_from_cart(request, pk):
    cart.remove(request, pk)
    return redirect("cart")

def view_cart(request):
    lines, total = cart.contents(request)
    return render(request, "store/cart.html", {"lines": lines, "total": total})

def checkout(request):
    lines, total = cart.contents(request)
    if not lines:
        return redirect("home")
    form = CheckoutForm(request.POST or None)
    if form.is_valid():
        order = form.save(commit=False)
        order.total = total
        order.items = ", ".join(f"{l['qty']} x {l['product'].name}" for l in lines)
        order.save()
        request.session["cart"] = {}
        return render(request, "store/success.html", {"order": order})
    return render(request, "store/checkout.html", {"form": form, "total": total})

def health(request):
    return HttpResponse("OK")