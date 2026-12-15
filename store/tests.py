from django.contrib.auth.models import User
from django.test import TestCase
from .models import Order, Product


class StoreTests(TestCase):
    def setUp(self):
        self.p = Product.objects.create(name="Tee", category="men", price=900, stock=5)
        User.objects.create_user("sheryl", password="test-pass-123")

    def test_pages_load(self):
        for url in ["/", "/deals/", "/about/", "/health/", "/accounts/login/", "/signup/"]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_cart_needs_login(self):
        r = self.client.post(f"/cart/add/{self.p.pk}/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/accounts/login/", r.url)

    def test_order_reduces_stock(self):
        self.client.login(username="sheryl", password="test-pass-123")
        self.client.post(f"/cart/add/{self.p.pk}/", {"quantity": 2})
        self.client.post("/checkout/", {"name": "Test", "email": "test@example.com",
                                        "phone": "0700000000", "address": "Demo",
                                        "payment_method": "cod"})
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 3)
        self.assertEqual(Order.objects.get().total, 1800)

    def test_restock_sets_timestamp(self):
        self.p.stock = 10
        self.p.save()
        self.p.refresh_from_db()
        self.assertIsNotNone(self.p.restocked_at)
        
    def test_dashboard_is_staff_only(self):
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)
        self.client.login(username="sheryl", password="test-pass-123")
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)

    def test_staff_can_restock(self):
        User.objects.create_user("boss", password="test-pass-123", is_staff=True)
        self.client.login(username="boss", password="test-pass-123")
        self.client.post(f"/dashboard/products/{self.p.pk}/restock/", {"quantity": 5})
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 10)