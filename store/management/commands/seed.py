from django.core.management.base import BaseCommand
from store.models import Product

class Command(BaseCommand):
    def handle(self, *args, **options):
        data = [
            ("Dress", "women", 2500, "👗"),
            ("Blouse", "women", 1400, "👚"),
            ("Classic Tee", "men", 900, "👕"),
            ("Denim Trousers", "men", 1800, "👖"),
            ("Kids Hoodie", "kids", 1200, "🧥"),
        ]
        images = ["dress.jpg", "blouse.jpg", "tee.jpg", "trousers.jpg", "hoodie.jpg"]
        for (name, category, price, emoji), image in zip(data, images):
            Product.objects.update_or_create(
                name=name,
                defaults={"category": category, "price": price,
                          "emoji": emoji, "image": image},
            )
        self.stdout.write("Sample products added")