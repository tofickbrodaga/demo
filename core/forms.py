from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.forms import inlineformset_factory
from .models import User, Product, Order, OrderItem


class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Имя пользователя"
        self.fields['password'].label = "Пароль пользователя"


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "article",
            "name",
            "unit",
            "price",
            "manufacturer",
            "supplier",
            "category",
            "discount",
            "quantity",
            "description",
            "photo",
        ]


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "delivery_date",
            "pickup_point",
            "client_name",
            "pickup_code",
            "status",
        ]
        widgets = {
            "delivery_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    fields=("product", "count"),
    extra=1,
    can_delete=True,
)
