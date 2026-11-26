from django.test import TestCase
from django.urls import reverse
from .models import Category, Product


class StorePageTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="برنامه‌نویسی")
        Product.objects.create(
            category=category, name="آموزش پایتون", price=250000, stock=5
        )

    def test_home_page_returns_200(self):
        response = self.client.get(reverse("store:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "آموزش پایتون")

    def test_product_search(self):
        response = self.client.get(reverse("store:home"), {"q": "پایتون"})
        self.assertContains(response, "آموزش پایتون")
