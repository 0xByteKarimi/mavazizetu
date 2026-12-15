from django.contrib import admin
from django.utils.html import format_html
from .models import Order, Product

admin.site.site_header = "mavazizetu shop admin"
admin.site.site_title = "mavazizetu admin"
admin.site.index_title = "Manage products and orders"


class StockLevelFilter(admin.SimpleListFilter):
    title = "stock level"
    parameter_name = "level"

    def lookups(self, request, model_admin):
        return [("out", "Out of stock"), ("low", "Low (1 to 5)"), ("ok", "In stock (6+)")]

    def queryset(self, request, queryset):
        if self.value() == "out":
            return queryset.filter(stock=0)
        if self.value() == "low":
            return queryset.filter(stock__range=(1, 5))
        if self.value() == "ok":
            return queryset.filter(stock__gte=6)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "category", "price", "discount_percent", "stock", "restocked_at")
    list_display_links = ("name",)
    list_editable = ("price", "discount_percent", "stock")
    list_filter = (StockLevelFilter, "category")
    search_fields = ("name",)
    actions = ["restock_10"]
    readonly_fields = ("preview",)
    fields = ("name", "category", "price", "discount_percent", "stock",
              "description", "photo", "preview", "emoji", "image")

    @admin.display(description="Photo")
    def thumb(self, obj):
        if obj.image_url:
            return format_html('<img src="{}" height="48">', obj.image_url)
        return "-"

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj.image_url:
            return format_html('<img src="{}" height="160">', obj.image_url)
        return "No photo yet"

    @admin.action(description="Restock: add 10 units to selected products")
    def restock_10(self, request, queryset):
        count = 0
        for product in queryset:
            product.stock += 10
            product.save()
            count += 1
        self.message_user(request, f"Restocked {count} product(s).")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "payment_method", "total", "created")
    list_filter = ("payment_method", "created")
    search_fields = ("name", "email", "phone")
    readonly_fields = ("user", "name", "email", "phone", "address",
                       "payment_method", "total", "items", "created")

    def has_add_permission(self, request):
        return False