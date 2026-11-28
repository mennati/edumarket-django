import uuid
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="نام دسته‌بندی")),
                ("slug", models.SlugField(allow_unicode=True, blank=True, max_length=120, unique=True, verbose_name="شناسه نشانی")),
                ("description", models.CharField(blank=True, max_length=240, verbose_name="توضیح کوتاه")),
                ("is_active", models.BooleanField(default=True, verbose_name="فعال")),
            ],
            options={"verbose_name": "دسته‌بندی", "verbose_name_plural": "دسته‌بندی‌ها", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=180, verbose_name="نام محصول")),
                ("slug", models.SlugField(allow_unicode=True, blank=True, max_length=200, unique=True, verbose_name="شناسه نشانی")),
                ("sku", models.CharField(blank=True, max_length=40, null=True, unique=True, verbose_name="کد محصول")),
                ("description", models.TextField(blank=True, verbose_name="توضیحات")),
                ("price", models.DecimalField(decimal_places=0, max_digits=12, validators=[django.core.validators.MinValueValidator(Decimal("0"))], verbose_name="قیمت (تومان)")),
                ("stock", models.PositiveIntegerField(default=0, verbose_name="موجودی")),
                ("image", models.ImageField(blank=True, null=True, upload_to="products/%Y/%m/", verbose_name="تصویر محصول")),
                ("is_active", models.BooleanField(default=True, verbose_name="نمایش در فروشگاه")),
                ("is_featured", models.BooleanField(default=False, verbose_name="محصول ویژه")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="زمان ایجاد")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="آخرین ویرایش")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="products", to="store.category", verbose_name="دسته‌بندی")),
            ],
            options={"verbose_name": "محصول", "verbose_name_plural": "محصولات", "ordering": ["-created_at"], "indexes": [models.Index(fields=["is_active", "-created_at"], name="store_produ_is_acti_5bca4e_idx"), models.Index(fields=["category", "is_active"], name="store_produ_categor_95c38d_idx")]},
        ),
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="شناسه سفارش")),
                ("full_name", models.CharField(max_length=150, verbose_name="نام تحویل‌گیرنده")),
                ("phone", models.CharField(max_length=20, verbose_name="شماره تماس")),
                ("address", models.TextField(verbose_name="نشانی تحویل")),
                ("status", models.CharField(choices=[("pending", "در انتظار بررسی"), ("confirmed", "تأیید شده"), ("preparing", "در حال آماده‌سازی"), ("shipped", "ارسال شده"), ("delivered", "تحویل شده"), ("cancelled", "لغو شده")], db_index=True, default="pending", max_length=20, verbose_name="وضعیت")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="زمان ثبت")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="آخرین تغییر")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="orders", to=settings.AUTH_USER_MODEL, verbose_name="کاربر")),
            ],
            options={"verbose_name": "سفارش", "verbose_name_plural": "سفارش‌ها", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("product_name", models.CharField(max_length=180, verbose_name="نام محصول در زمان خرید")),
                ("quantity", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="تعداد")),
                ("unit_price", models.DecimalField(decimal_places=0, max_digits=12, validators=[django.core.validators.MinValueValidator(Decimal("0"))], verbose_name="قیمت واحد (تومان)")),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="store.order", verbose_name="سفارش")),
                ("product", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="order_items", to="store.product", verbose_name="محصول")),
            ],
            options={"verbose_name": "قلم سفارش", "verbose_name_plural": "اقلام سفارش"},
        ),
        migrations.AddConstraint(model_name="orderitem", constraint=models.UniqueConstraint(fields=("order", "product"), name="unique_product_per_order")),
    ]
