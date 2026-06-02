from django.contrib import admin
from .models import Order, OrderItem, PickupPoint, Product, Role, Supplier, User

admin.site.register(Role)
admin.site.register(User)
admin.site.register(Supplier)
admin.site.register(PickupPoint)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)
