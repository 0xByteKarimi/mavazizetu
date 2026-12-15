from decimal import Decimal
from django.conf import settings
from django.db import models
from django.templatetags.static import static
from django.utils import timezone


class Product(models.Model):
    CATEGORIES = [("women", "Women"), ("men", "Men"), ("kids", "Kids")]
    name = models.CharField(max_length=100, unique=True)
    restocked_at = models.DateTimeField(null=True, blank=True, editable=False)
    category = models.CharField(max_length=10, choices=CATEGORIES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_percent = models.PositiveIntegerField(default=0)
    stock = models.PositiveIntegerField(default=10)
    description = models.TextField(blank=True)
    photo = models.ImageField(upload_to="products/", blank=True)
    image = models.CharField(max_length=100, blank=True)  # file in static/store/images
    emoji = models.CharField(max_length=8, default="👗")

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        if self.photo:
            return self.photo.url
        if self.image:
            return static("store/images/" + self.image)
        return ""

    @property
    def on_sale(self):
        return self.discount_percent > 0

    @property
    def sale_price(self):
        if not self.on_sale:
            return self.price
        return (self.price * (100 - self.discount_percent) / 100).quantize(Decimal("0.01"))

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def low_stock(self):
        return 0 < self.stock <= 5

    def save(self, *args, **kwargs):
        if self.pk:
            old = Product.objects.filter(pk=self.pk).values_list("stock", flat=True).first()
            if old is not None and self.stock > old:
                self.restocked_at = timezone.now()
        super().save(*args, **kwargs)


class Order(models.Model):
    PAYMENT = [
        ("mpesa", "M-Pesa"),
        ("cod", "Cash on delivery"),
        ("card", "Card on delivery"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                             on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    email = models.EmailField(default="")
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    payment_method = models.CharField(max_length=10, choices=PAYMENT, default="mpesa")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    items = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)