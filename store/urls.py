from django.urls import path
from . import views
from . import dashboard

urlpatterns = [
    path("", views.home, name="home"),
    path("product/<int:pk>/", views.detail, name="detail"),
    path("cart/", views.view_cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("health/", views.health, name="health"),
    path("deals/", views.deals, name="deals"),
    path("about/", views.about, name="about"),
    path("signup/", views.signup, name="signup"),
        path("dashboard/", dashboard.overview, name="dash"),
    path("dashboard/orders/", dashboard.orders, name="dash_orders"),
    path("dashboard/products/", dashboard.products, name="dash_products"),
    path("dashboard/products/add/", dashboard.product_form, name="dash_product_add"),
    path("dashboard/products/<int:pk>/edit/", dashboard.product_form, name="dash_product_edit"),
    path("dashboard/products/<int:pk>/restock/", dashboard.restock, name="dash_restock"),
]