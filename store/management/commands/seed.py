from django.core.management.base import BaseCommand
from store.models import Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        data = [
            ("Dress", "women", 2500, "👗", "dress.jpg", 3, 0),
            ("Blouse", "women", 1400, "👚", "blouse.jpg", 8, 20),
            ("Classic Tee", "men", 900, "👕", "tee.jpg", 20, 0),
            ("Denim Trousers", "men", 1800, "👖", "trousers.jpg", 0, 10),
            ("Kids Hoodie", "kids", 1200, "🧥", "hoodie.jpg", 2, 15),
        ]
        for name, category, price, emoji, image, stock, discount in data:
            Product.objects.update_or_create(
                name=name,
                defaults={"category": category, "price": price, "emoji": emoji,
                          "image": image, "stock": stock, "discount_percent": discount},
            )
        self.stdout.write("Sample products added")