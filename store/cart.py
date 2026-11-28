from decimal import Decimal

from .models import Product


class Cart:
    SESSION_KEY = "edumarket_cart"

    def __init__(self, request):
        self.session = request.session
        raw_cart = self.session.get(self.SESSION_KEY, {})
        self.cart = {}
        if isinstance(raw_cart, dict):
            for product_id, payload in raw_cart.items():
                try:
                    quantity = int(payload.get("quantity", 0))
                    normalized_id = str(int(product_id))
                except (AttributeError, TypeError, ValueError):
                    continue
                if quantity > 0:
                    self.cart[normalized_id] = {"quantity": quantity}

    def _save(self):
        self.session[self.SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1, override=False):
        if not product.is_active:
            raise ValueError("این محصول در فروشگاه فعال نیست.")
        key = str(product.pk)
        current = self.cart.get(key, {}).get("quantity", 0)
        new_quantity = quantity if override else current + quantity
        if new_quantity <= 0:
            self.remove(product)
            return
        if new_quantity > product.stock:
            raise ValueError("تعداد انتخاب‌شده از موجودی انبار بیشتر است.")
        self.cart[key] = {"quantity": new_quantity}
        self._save()

    def remove(self, product):
        self.cart.pop(str(product.pk), None)
        self._save()

    def clear(self):
        self.cart = {}
        self._save()

    def __iter__(self):
        ids = [int(product_id) for product_id in self.cart]
        products = Product.objects.filter(pk__in=ids, is_active=True).select_related("category")
        by_id = {str(product.pk): product for product in products}
        for product_id, payload in self.cart.items():
            product = by_id.get(product_id)
            if product is None:
                continue
            quantity = payload["quantity"]
            yield {
                "product": product,
                "quantity": quantity,
                "unit_price": product.price,
                "total_price": product.price * quantity,
                "available": quantity <= product.stock,
            }

    def __len__(self):
        return sum(item["quantity"] for item in self.cart.values())

    @property
    def total_price(self):
        return sum((item["total_price"] for item in self), Decimal("0"))
