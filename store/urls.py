from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("product/<int:pk>/", views.detail, name="detail"),
    path("cart/", views.view_cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("health/", views.health, name="health"),
]