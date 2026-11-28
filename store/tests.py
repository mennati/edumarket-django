from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .cart import Cart
from .models import Category, Order, OrderItem, Product


class StoreTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="برنامه‌نویسی")
        self.product = Product.objects.create(
            category=self.category,
            name="کتاب آموزش پایتون",
            sku="PY-001",
            price=250000,
            stock=8,
        )
        self.user = User.objects.create_user(username="tester", password="Strong-pass-123")


class CatalogTests(StoreTestCase):
    def test_home_page_displays_product(self):
        response = self.client.get(reverse("store:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)

    def test_search_filters_products(self):
        response = self.client.get(reverse("store:home"), {"q": "پایتون"})
        self.assertContains(response, self.product.name)

    def test_inactive_product_is_not_public(self):
        self.product.is_active = False
        self.product.save()
        response = self.client.get(reverse("store:home"))
        self.assertNotContains(response, self.product.name)


class CartTests(StoreTestCase):
    def test_add_to_cart_requires_post(self):
        response = self.client.get(reverse("store:cart_add", args=[self.product.pk]))
        self.assertEqual(response.status_code, 405)

    def test_add_to_cart_updates_session(self):
        response = self.client.post(reverse("store:cart_add", args=[self.product.pk]), {"quantity": 2})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session[Cart.SESSION_KEY][str(self.product.pk)]["quantity"], 2)

    def test_cart_rejects_quantity_above_stock(self):
        response = self.client.post(reverse("store:cart_add", args=[self.product.pk]), {"quantity": 99})
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(str(self.product.pk), self.client.session.get(Cart.SESSION_KEY, {}))


class OrderTests(StoreTestCase):
    def test_checkout_requires_login(self):
        response = self.client.get(reverse("store:checkout"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_successful_checkout_creates_order_and_decreases_stock(self):
        self.client.login(username="tester", password="Strong-pass-123")
        self.client.post(reverse("store:cart_add", args=[self.product.pk]), {"quantity": 2})
        response = self.client.post(reverse("store:checkout"), {
            "full_name": "کاربر آزمایشی",
            "phone": "09123456789",
            "address": "تهران، خیابان نمونه، پلاک ۱۰",
        })
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=self.user)
        item = OrderItem.objects.get(order=order)
        self.product.refresh_from_db()
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.unit_price, Decimal("250000"))
        self.assertEqual(self.product.stock, 6)
        self.assertEqual(order.total_price, Decimal("500000"))

    def test_user_cannot_view_another_users_order(self):
        other = User.objects.create_user(username="other", password="Strong-pass-123")
        order = Order.objects.create(user=other, full_name="کاربر دیگر", phone="09123456789", address="نشانی")
        self.client.login(username="tester", password="Strong-pass-123")
        response = self.client.get(reverse("store:order_detail", args=[order.number]))
        self.assertEqual(response.status_code, 404)
