from django.db import models

class Product(models.Model):
    CATEGORIES = [("women", "Women"), ("men", "Men"), ("kids", "Kids")]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)
    emoji = models.CharField(max_length=8, default="👗")
    image = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

class Order(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    items = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)