import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order


class CheckoutForm(forms.ModelForm):
    required_css_class = "required"

    class Meta:
        model = Order
        fields = ["name", "email", "phone", "address", "payment_method"]
        labels = {
            "name": "Full name",
            "email": "Email address (to track your order)",
            "phone": "Phone number",
            "address": "Delivery location",
            "payment_method": "How would you like to pay?",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Mary Wanjiku"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "0712345678"}),
            "address": forms.TextInput(attrs={"placeholder": "Town, estate, building"}),
            "payment_method": forms.RadioSelect,
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if not re.fullmatch(r"\+?\d{9,13}", phone):
            raise forms.ValidationError("Enter a valid phone number, e.g. 0712345678.")
        return phone


class SignupForm(UserCreationForm):
    required_css_class = "required"
    email = forms.EmailField(label="Email address")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

from .models import Product


class ProductForm(forms.ModelForm):
    required_css_class = "required"

    class Meta:
        model = Product
        fields = ["name", "category", "price", "discount_percent", "stock", "description", "photo"]
        labels = {"discount_percent": "Discount (%)", "photo": "Product photo"}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def clean_discount_percent(self):
        discount = self.cleaned_data["discount_percent"]
        if discount > 90:
            raise forms.ValidationError("Discount can be at most 90%.")
        return discount

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and hasattr(photo, "content_type") and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Photo must be under 5 MB.")
        return photo