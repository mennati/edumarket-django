from django.contrib import admin
from .models import Category, Order, OrderItem, Product

admin.site.site_header = "مدیریت بازار آموزش"
admin.site.site_title = "مدیریت بازار آموزش"
admin.site.index_title = "مدیریت فروشگاه و سفارش‌ها"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "sku", "category", "price", "stock", "is_active", "is_featured")
    list_filter = ("is_active", "is_featured", "category")
    search_fields = ("name", "sku", "description")
    list_editable = ("price", "stock", "is_active", "is_featured")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("product", "product_name", "quantity", "unit_price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "user", "full_name", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("number", "full_name", "phone", "user__username")
    readonly_fields = ("number", "user", "full_name", "phone", "address", "created_at", "updated_at")
    list_editable = ("status",)
    inlines = [OrderItemInline]
