from .models import Product

def add(request, product_id, qty=1):
    cart = request.session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + qty
    request.session["cart"] = cart

def remove(request, product_id):
    cart = request.session.get("cart", {})
    cart.pop(str(product_id), None)
    request.session["cart"] = cart

def contents(request):
    cart = request.session.get("cart", {})
    lines = []
    for product in Product.objects.filter(id__in=cart.keys()):
        qty = cart[str(product.id)]
        lines.append({"product": product, "qty": qty, "subtotal": product.sale_price * qty})
    return lines, sum(line["subtotal"] for line in lines)