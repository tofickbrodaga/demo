from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import redirect
from django.urls import reverse_lazy
from .models import *
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from .forms import CustomLoginForm, OrderForm, OrderItemFormSet, ProductForm

# Create your views here.
class UserLoginView(LoginView):
    template_name = "login.html"
    form_class = CustomLoginForm
    redirect_authenticated_user = True
    next_page = reverse_lazy("product_list")


class AdminOnlyMixin(UserPassesTestMixin):
    def test_func(self):
        return (
            self.request.user.is_authenticated
            and self.request.user.role
            and self.request.user.role.name == "admin"
        )


class AdminAndManagerMixin(UserPassesTestMixin):
    def test_func(self):
        return (
            self.request.user.is_authenticated
            and self.request.user.role
            and self.request.user.role.name in ["admin", "manager"]
        )


class AuthOptionalRoleContextMixin:
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        user = self.request.user
        role_name = user.role.name if user.is_authenticated and user.role else "guest"
        context["role_name"] = role_name
        return context


class ProductListView(AuthOptionalRoleContextMixin, ListView):
    model = Product
    template_name = "product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        queryset = Product.objects.all().select_related("supplier")
        search_query = self.request.GET.get("search", "")
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(manufacturer__icontains=search_query)
                | Q(category__icontains=search_query)
            )
        discount_range = self.request.GET.get("discount_range", "")
        if discount_range == "0-12.99":
            queryset = queryset.filter(discount__gte=0, discount__lte=12.99)
        elif discount_range == "13-30":
            queryset = queryset.filter(discount__gte=13, discount__lt=30)
        elif discount_range == "30-100":
            queryset = queryset.filter(discount__gte=30, discount__lte=100)

        sort = self.request.GET.get("sort", "")
        if sort == "quantity_asc":
            queryset = queryset.order_by("quantity", "name")
        elif sort == "quantity_desc":
            queryset = queryset.order_by("-quantity", "name")
        elif sort == "price_asc":
            queryset = queryset.order_by("price", "name")
        elif sort == "price_desc":
            queryset = queryset.order_by("-price", "name")
        elif sort == "discount_asc":
            queryset = queryset.order_by("discount", "name")
        elif sort == "discount_desc":
            queryset = queryset.order_by("-discount", "name")
        return queryset

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["current_search"] = self.request.GET.get("search", "")
        context["current_discount_range"] = self.request.GET.get("discount_range", "")
        context["current_sort"] = self.request.GET.get("sort", "")

        return context


class ProductCreateView(LoginRequiredMixin, AdminOnlyMixin, CreateView):
    model = Product
    template_name = "product_form.html"
    form_class = ProductForm
    success_url = reverse_lazy("product_list")


class ProductUpdateView(LoginRequiredMixin, AdminOnlyMixin, UpdateView):
    model = Product
    template_name = "product_form.html"
    form_class = ProductForm
    success_url = reverse_lazy("product_list")


class ProductDeleteView(LoginRequiredMixin, AdminOnlyMixin, DeleteView):
    model = Product
    template_name = "product_confirm_delete.html"
    success_url = reverse_lazy("product_list")


class OrderListView(LoginRequiredMixin, AdminAndManagerMixin, AuthOptionalRoleContextMixin, ListView):
    model = Order
    template_name = "order_list.html"
    context_object_name = "orders"

    def get_queryset(self):
        return Order.objects.select_related("pickup_point", "user").prefetch_related(
            "items__product"
        ).order_by("-order_date")


class OrderCreateView(LoginRequiredMixin, AdminOnlyMixin, CreateView):
    model = Order
    template_name = "order_form.html"
    form_class = OrderForm
    success_url = reverse_lazy("order_list")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["formset"] = OrderItemFormSet(self.request.POST)
        else:
            context["formset"] = OrderItemFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context["formset"]
        if formset.is_valid():
            form.instance.user = self.request.user
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))


class OrderUpdateView(LoginRequiredMixin, AdminOnlyMixin, UpdateView):
    model = Order
    template_name = "order_form.html"
    form_class = OrderForm
    success_url = reverse_lazy("order_list")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["formset"] = OrderItemFormSet(self.request.POST, instance=self.object)
        else:
            context["formset"] = OrderItemFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context["formset"]
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))


class OrderDeleteView(LoginRequiredMixin, AdminOnlyMixin, DeleteView):
    model = Order
    template_name = "order_confirm_delete.html"
    success_url = reverse_lazy("order_list")


def guest_login_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect(reverse_lazy("product_list"))
    return HttpResponseRedirect(reverse_lazy("product_list"))