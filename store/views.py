from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, SignUpForm
from .models import Category, Order, Product
from .services.orders import StockError, create_order


def home(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    categories = Category.objects.filter(is_active=True)
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "newest")

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(sku__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug, category__is_active=True)
    if sort == "price_asc":
        products = products.order_by("price", "-created_at")
    elif sort == "price_desc":
        products = products.order_by("-price", "-created_at")
    elif sort == "name":
        products = products.order_by("name")
    else:
        products = products.order_by("-is_featured", "-created_at")

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "store/home.html", {
        "page_obj": page_obj,
        "products": page_obj.object_list,
        "categories": categories,
        "query": query,
        "selected_category": category_slug,
        "selected_sort": sort,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug, is_active=True, category__is_active=True)
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    return render(request, "store/product_detail.html", {"product": product, "related_products": related_products})


def signup(request):
    if request.user.is_authenticated:
        return redirect("store:home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "حساب کاربری شما با موفقیت ساخته شد.")
        return redirect("store:home")
    return render(request, "registration/signup.html", {"form": form})


def cart_detail(request):
    return render(request, "store/cart.html", {"cart": Cart(request)})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    try:
        quantity = int(request.POST.get("quantity", 1))
        if quantity < 1:
            raise ValueError
        Cart(request).add(product, quantity)
        messages.success(request, f"«{product.name}» به سبد خرید اضافه شد.")
    except (ValueError, TypeError):
        messages.error(request, "تعداد واردشده معتبر نیست یا از موجودی بیشتر است.")
    return redirect("store:cart_detail")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
        if quantity < 1:
            raise ValueError
        Cart(request).add(product, quantity, override=True)
        messages.success(request, "سبد خرید به‌روزرسانی شد.")
    except (ValueError, TypeError):
        messages.error(request, "تعداد واردشده معتبر نیست یا از موجودی بیشتر است.")
    return redirect("store:cart_detail")


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Cart(request).remove(product)
    messages.info(request, "محصول از سبد خرید حذف شد.")
    return redirect("store:cart_detail")


@login_required
def checkout(request):
    cart = Cart(request)
    if not list(cart):
        messages.warning(request, "سبد خرید شما خالی است.")
        return redirect("store:home")

    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            order = create_order(user=request.user, checkout_data=form.cleaned_data, cart=cart)
            cart.clear()
            messages.success(request, f"سفارش شما با شناسه {str(order.number)[:8]} ثبت شد.")
            return redirect("store:order_detail", order_number=order.number)
        except StockError as exc:
            form.add_error(None, str(exc))

    return render(request, "store/checkout.html", {"form": form, "cart": cart})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/order_list.html", {"orders": orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=order_number, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})
