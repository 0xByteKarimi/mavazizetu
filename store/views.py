from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from datetime import timedelta
from django.utils import timezone

from . import cart
from .forms import CheckoutForm, SignupForm
from .models import Product


def home(request):
    category = request.GET.get("category")
    products = Product.objects.all()
    if category:
        products = products.filter(category=category)
    since = timezone.now() - timedelta(days=7)
    restocked = list(
        Product.objects.filter(restocked_at__gte=since, stock__gt=0).order_by("-restocked_at")[:5]
    )
    restock_key = restocked[0].restocked_at.isoformat() if restocked else ""
    return render(request, "store/home.html",
                  {"products": products, "restocked": restocked, "restock_key": restock_key})


def deals(request):
    products = Product.objects.filter(discount_percent__gt=0, stock__gt=0)
    return render(request, "store/deals.html", {"products": products})


def about(request):
    return render(request, "store/about.html")


def detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "store/detail.html", {"product": product})


def signup(request):
    form = SignupForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if not request.user.is_authenticated:
        messages.info(request, "Please log in or create an account to add items to your cart.")
        return redirect_to_login(reverse("detail", args=[pk]))
    try:
        qty = int(request.POST.get("quantity", 1))
    except ValueError:
        qty = 1
    qty = max(1, min(qty, 20))
    in_cart = request.session.get("cart", {}).get(str(pk), 0)
    room = product.stock - in_cart
    if room <= 0:
        messages.error(request, f"Sorry, no more {product.name} available.")
        return redirect("detail", pk=pk)
    if qty > room:
        qty = room
        messages.warning(request, f"Only {product.stock} of {product.name} in stock, so we added what is available.")
    cart.add(request, pk, qty)
    return redirect("cart")


@require_POST
def remove_from_cart(request, pk):
    cart.remove(request, pk)
    return redirect("cart")


def view_cart(request):
    lines, total = cart.contents(request)
    return render(request, "store/cart.html", {"lines": lines, "total": total})


@login_required
def checkout(request):
    lines, total = cart.contents(request)
    if not lines:
        return redirect("home")
    form = CheckoutForm(request.POST or None, initial={"email": request.user.email})
    if form.is_valid():
        with transaction.atomic():
            for l in lines:
                product = Product.objects.select_for_update().get(pk=l["product"].pk)
                if product.stock < l["qty"]:
                    messages.error(request, f"Sorry, only {product.stock} of {product.name} left.")
                    return redirect("cart")
            for l in lines:
                Product.objects.filter(pk=l["product"].pk).update(stock=F("stock") - l["qty"])
            order = form.save(commit=False)
            order.user = request.user
            order.total = total
            order.items = ", ".join(f"{l['qty']} x {l['product'].name}" for l in lines)
            order.save()
        send_mail(
            subject=f"mavazizetu: order #{order.pk} received",
            message=(
                f"Hi {order.name},\n\nYour order has been received.\n\n"
                f"Items: {order.items}\nTotal: KSh {order.total}\n"
                f"Payment: {order.get_payment_method_display()}\n"
                f"Delivery: {order.address}\n\nThank you for shopping with mavazizetu!"
            ),
            from_email=None,
            recipient_list=[order.email],
            fail_silently=True,
        )
        request.session["cart"] = {}
        return render(request, "store/success.html", {"order": order})
    return render(request, "store/checkout.html", {"form": form, "total": total})

def health(request):
    return HttpResponse("OK")