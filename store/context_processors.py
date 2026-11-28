from .cart import Cart


def store_context(request):
    return {"cart_item_count": len(Cart(request))}
