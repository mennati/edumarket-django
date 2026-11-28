from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, LoginTokenView, LogoutTokenView, OrderViewSet, ProductViewSet, RegistrationView

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="api-category")
router.register("products", ProductViewSet, basename="api-product")
router.register("orders", OrderViewSet, basename="api-order")

urlpatterns = [
    path("auth/register/", RegistrationView.as_view(), name="api-register"),
    path("auth/token/", LoginTokenView.as_view(), name="api-token"),
    path("auth/logout/", LogoutTokenView.as_view(), name="api-logout"),
    path("", include(router.urls)),
]
