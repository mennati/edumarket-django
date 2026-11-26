from decimal import Decimal
from .models import Product


class Cart:
    SESSION_KEY = "edumarket_cart"

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get(self.SESSION_KEY, {})

    def save(self):
        self.session[self.SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1, override=False):
        key = str(product.pk)
        current = self.cart.get(key, {"quantity": 0})
        new_quantity = quantity if override else current["quantity"] + quantity
        if new_quantity < 1:
            self.remove(product)
            return
        if new_quantity > product.stock:
            raise ValueError("تعداد انتخاب‌شده بیشتر از موجودی انبار است.")
        self.cart[key] = {"quantity": new_quantity}
        self.save()

    def remove(self, product):
        self.cart.pop(str(product.pk), None)
        self.save()

    def clear(self):
        self.cart = {}
        self.save()

    def __iter__(self):
        ids = [int(pk) for pk in self.cart.keys()]
        products = Product.objects.filter(id__in=ids, is_active=True)
        for product in products:
            quantity = self.cart[str(product.pk)]["quantity"]
            yield {
                "product": product,
                "quantity": quantity,
                "unit_price": product.price,
                "total_price": product.price * quantity,
            }

    def __len__(self):
        return sum(item["quantity"] for item in self.cart.values())

    @property
    def total_price(self):
        return sum(item["product"].price * item["quantity"] for item in self)
