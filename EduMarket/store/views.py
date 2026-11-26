from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, SignUpForm
from .models import Category, Order, OrderItem, Product


def home(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        products = products.filter(category_id=int(category_id))
    return render(request, "store/home.html", {
        "products": products,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category_id,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "store/product_detail.html", {"product": product})


def signup(request):
    if request.user.is_authenticated:
        return redirect("store:home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "حساب کاربری شما ساخته شد.")
        return redirect("store:home")
    return render(request, "registration/signup.html", {"form": form})


def cart_detail(request):
    return render(request, "store/cart.html", {"cart": Cart(request)})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    try:
        quantity = int(request.POST.get("quantity", 1))
        if quantity < 1:
            raise ValueError
        Cart(request).add(product, quantity)
        messages.success(request, "محصول به سبد خرید اضافه شد.")
    except (ValueError, TypeError):
        messages.error(request, "تعداد واردشده نامعتبر است یا از موجودی بیشتر است.")
    return redirect("store:cart_detail")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    try:
        quantity = int(request.POST.get("quantity", 1))
        Cart(request).add(product, quantity, override=True)
        messages.success(request, "سبد خرید به‌روزرسانی شد.")
    except (ValueError, TypeError):
        messages.error(request, "تعداد نامعتبر است یا از موجودی بیشتر است.")
    return redirect("store:cart_detail")


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Cart(request).remove(product)
    messages.info(request, "محصول از سبد خرید حذف شد.")
    return redirect("store:cart_detail")


@login_required
def checkout(request):
    cart = Cart(request)
    items = list(cart)
    if not items:
        messages.warning(request, "سبد خرید شما خالی است.")
        return redirect("store:home")

    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                # Lock rows on databases that support select_for_update.
                product_ids = [item["product"].pk for item in items]
                locked = {
                    p.pk: p for p in Product.objects.select_for_update().filter(
                        pk__in=product_ids, is_active=True
                    )
                }
                for item in items:
                    product = locked.get(item["product"].pk)
                    if product is None or product.stock < item["quantity"]:
                        raise ValueError("موجودی یکی از محصولات کافی نیست؛ سبد خرید را اصلاح کنید.")

                order = form.save(commit=False)
                order.user = request.user
                order.save()

                for item in items:
                    product = locked[item["product"].pk]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=item["quantity"],
                        price=product.price,
                    )
                    product.stock -= item["quantity"]
                    product.save(update_fields=["stock"])

            cart.clear()
            messages.success(request, f"سفارش شما با شماره {order.pk} ثبت شد.")
            return redirect("store:order_list")
        except ValueError as exc:
            form.add_error(None, str(exc))

    return render(request, "store/checkout.html", {"form": form, "cart": cart})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return render(request, "store/order_list.html", {"orders": orders})
