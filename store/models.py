import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True, verbose_name="شناسه نشانی")
    description = models.CharField(max_length=240, blank=True, verbose_name="توضیح کوتاه")
    is_active = models.BooleanField(default=True, verbose_name="فعال")

    class Meta:
        ordering = ["name"]
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True) or "category"
            candidate, number = base, 1
            while Category.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                number += 1
                candidate = f"{base}-{number}"
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name="دسته‌بندی")
    name = models.CharField(max_length=180, verbose_name="نام محصول")
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, blank=True, verbose_name="شناسه نشانی")
    sku = models.CharField(max_length=40, unique=True, null=True, blank=True, verbose_name="کد محصول")
    description = models.TextField(blank=True, verbose_name="توضیحات")
    price = models.DecimalField(max_digits=12, decimal_places=0, validators=[MinValueValidator(Decimal("0"))], verbose_name="قیمت (تومان)")
    stock = models.PositiveIntegerField(default=0, verbose_name="موجودی")
    image = models.ImageField(upload_to="products/%Y/%m/", blank=True, null=True, verbose_name="تصویر محصول")
    is_active = models.BooleanField(default=True, verbose_name="نمایش در فروشگاه")
    is_featured = models.BooleanField(default=False, verbose_name="محصول ویژه")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین ویرایش")

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["is_active", "-created_at"], name="store_produ_is_acti_5bca4e_idx"), models.Index(fields=["category", "is_active"], name="store_produ_categor_95c38d_idx")]
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True) or "product"
            candidate, number = base, 1
            while Product.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                number += 1
                candidate = f"{base}-{number}"
            self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def in_stock(self):
        return self.is_active and self.stock > 0

    def get_absolute_url(self):
        return reverse("store:product_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار بررسی"
        CONFIRMED = "confirmed", "تأیید شده"
        PREPARING = "preparing", "در حال آماده‌سازی"
        SHIPPED = "shipped", "ارسال شده"
        DELIVERED = "delivered", "تحویل شده"
        CANCELLED = "cancelled", "لغو شده"

    number = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="شناسه سفارش")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders", verbose_name="کاربر")
    full_name = models.CharField(max_length=150, verbose_name="نام تحویل‌گیرنده")
    phone = models.CharField(max_length=20, verbose_name="شماره تماس")
    address = models.TextField(verbose_name="نشانی تحویل")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True, verbose_name="وضعیت")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="زمان ثبت")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین تغییر")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

    @property
    def total_price(self):
        return sum((item.line_total for item in self.items.all()), Decimal("0"))

    def __str__(self):
        return f"سفارش {str(self.number)[:8]}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="سفارش")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items", verbose_name="محصول")
    product_name = models.CharField(max_length=180, verbose_name="نام محصول در زمان خرید")
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name="تعداد")
    unit_price = models.DecimalField(max_digits=12, decimal_places=0, validators=[MinValueValidator(Decimal("0"))], verbose_name="قیمت واحد (تومان)")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order", "product"], name="unique_product_per_order")]
        verbose_name = "قلم سفارش"
        verbose_name_plural = "اقلام سفارش"

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"
