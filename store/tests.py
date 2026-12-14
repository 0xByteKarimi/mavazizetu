from django.test import TestCase
from .models import Order, Product

class StoreTests(TestCase):
    def setUp(self):
        self.p = Product.objects.create(name="Tee", category="men", price=900)

    def test_pages_load(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/health/").content, b"OK")

    def test_order(self):
        self.client.post(f"/cart/add/{self.p.pk}/")
        self.client.post("/checkout/", {"name": "Test", "phone": "0700000000", "address": "Demo"})
        self.assertEqual(Order.objects.get().total, 900)