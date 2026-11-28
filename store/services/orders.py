from django.db import transaction

from store.models import Order, OrderItem, Product


class StockError(Exception):
    """Raised when an order cannot be fulfilled from current inventory."""


def _normalize_items(items):
    normalized = []
    for item in items:
        if isinstance(item, dict):
            product_id = item.get("product_id")
            if product_id is None and item.get("product") is not None:
                product_id = item["product"].pk
            quantity = item.get("quantity")
        else:
            product_id, quantity = item
        try:
            product_id, quantity = int(product_id), int(quantity)
        except (TypeError, ValueError):
            raise StockError("اطلاعات یکی از اقلام سفارش معتبر نیست.")
        if product_id < 1 or quantity < 1:
            raise StockError("شناسه محصول و تعداد باید مقادیر مثبت باشند.")
        normalized.append((product_id, quantity))

    if not normalized:
        raise StockError("سبد خرید خالی است.")
    if len({product_id for product_id, _ in normalized}) != len(normalized):
        raise StockError("هر محصول باید فقط یک‌بار در سفارش ثبت شود.")
    return normalized


@transaction.atomic
def create_order_from_items(*, user, checkout_data, items):
    """Create an order atomically after locking and validating current inventory.

    Row-level locks are effective on databases such as PostgreSQL. SQLite does
    not provide equivalent row-locking semantics for concurrent production use.
    """
    normalized_items = _normalize_items(items)
    product_ids = [product_id for product_id, _ in normalized_items]
    locked_products = {
        product.pk: product
        for product in Product.objects.select_for_update().filter(
            pk__in=product_ids, is_active=True, category__is_active=True
        ).order_by("pk")
    }

    validated_rows = []
    for product_id, quantity in normalized_items:
        product = locked_products.get(product_id)
        if product is None:
            raise StockError("یکی از محصولات دیگر در دسترس نیست؛ فهرست سفارش را بررسی کنید.")
        if quantity > product.stock:
            raise StockError(f"موجودی «{product.name}» کافی نیست. موجودی فعلی: {product.stock} عدد.")
        validated_rows.append((product, quantity))

    order = Order.objects.create(user=user, **checkout_data)
    order_items = []
    for product, quantity in validated_rows:
        order_items.append(OrderItem(
            order=order,
            product=product,
            product_name=product.name,
            quantity=quantity,
            unit_price=product.price,
        ))
        product.stock -= quantity
        product.save(update_fields=["stock", "updated_at"])

    OrderItem.objects.bulk_create(order_items)
    return order


def create_order(*, user, checkout_data, cart):
    """Compatibility adapter for the server-rendered session cart."""
    rows = list(cart)
    return create_order_from_items(
        user=user,
        checkout_data=checkout_data,
        items=[{"product_id": row["product"].pk, "quantity": row["quantity"]} for row in rows],
    )
