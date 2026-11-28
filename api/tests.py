from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from rest_framework import status

from store.models import Category, Order, Product

User = get_user_model()


class PublicCatalogApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="برنامه‌نویسی")
        self.product = Product.objects.create(
            category=self.category,
            name="کتاب آموزش پایتون",
            sku="API-PY-001",
            price=320000,
            stock=5,
        )

    def test_product_list_is_public_and_paginated(self):
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], self.product.slug)

    def test_product_search_filters_results(self):
        response = self.client.get("/api/v1/products/", {"search": "پایتون"})
        self.assertEqual(response.data["count"], 1)

    def test_inactive_products_are_hidden(self):
        self.product.is_active = False
        self.product.save()
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.data["count"], 0)

    def test_category_endpoint_includes_active_product_count(self):
        response = self.client.get("/api/v1/categories/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["product_count"], 1)


class OrderApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="برنامه‌نویسی")
        self.product = Product.objects.create(
            category=self.category,
            name="کتاب Django",
            sku="API-DJ-001",
            price=450000,
            stock=4,
        )
        self.user = User.objects.create_user(username="api-user", password="Strong-pass-123")
        self.other_user = User.objects.create_user(username="other-api-user", password="Strong-pass-123")

    def test_order_creation_requires_authentication(self):
        response = self.client.post("/api/v1/orders/", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_create_order(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/api/v1/orders/", {
            "full_name": "کاربر آزمایشی",
            "phone": "09123456789",
            "address": "تهران، خیابان نمونه",
            "items": [{"product_id": self.product.pk, "quantity": 2}],
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        order = Order.objects.get(user=self.user)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(str(response.data["total_price"]), "900000")

    def test_order_rejects_quantity_above_stock(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/api/v1/orders/", {
            "full_name": "کاربر آزمایشی",
            "phone": "09123456789",
            "address": "تهران",
            "items": [{"product_id": self.product.pk, "quantity": 5}],
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)

    def test_user_cannot_retrieve_another_users_order(self):
        order = Order.objects.create(
            user=self.other_user,
            full_name="کاربر دیگر",
            phone="09123456789",
            address="تهران",
        )
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/api/v1/orders/{order.number}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_login_returns_token_for_valid_credentials(self):
        response = self.client.post("/api/v1/auth/token/", {
            "username": "api-user",
            "password": "Strong-pass-123",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get("token"))

    def test_token_logout_revokes_current_token(self):
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.post("/api/v1/auth/logout/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(pk=token.pk).exists())

    def test_registration_creates_user_and_token(self):
        response = self.client.post("/api/v1/auth/register/", {
            "username": "new-api-user",
            "email": "new@example.com",
            "password": "A-strong-password-123",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertTrue(response.data.get("token"))
        self.assertTrue(User.objects.filter(username="new-api-user").exists())
