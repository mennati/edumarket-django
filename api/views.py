from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status, viewsets
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

from store.models import Category, Order, Product
from store.services.orders import StockError, create_order_from_items

from .pagination import StandardResultsSetPagination
from .serializers import (
    CategorySerializer,
    OrderCreateSerializer,
    OrderReadSerializer,
    ProductSerializer,
    RegistrationSerializer,
)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardResultsSetPagination
    lookup_field = "slug"

    def get_queryset(self):
        queryset = Product.objects.filter(
            is_active=True,
            category__is_active=True,
        ).select_related("category")

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__slug=category)

        featured = self.request.query_params.get("featured")
        if featured in {"true", "false"}:
            queryset = queryset.filter(is_featured=(featured == "true"))

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(sku__icontains=search)
            )

        ordering = self.request.query_params.get("ordering", "-created_at")
        allowed_ordering = {"created_at", "-created_at", "price", "-price", "name", "-name"}
        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering, "pk")
        return queryset


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    lookup_field = "slug"

    def get_queryset(self):
        return Category.objects.filter(is_active=True).annotate(
            product_count=Count("products", filter=Q(products__is_active=True))
        ).order_by("name")


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AnonRateThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"user": {"id": user.pk, "username": user.get_username(), "email": user.email}, "token": token.key},
            status=status.HTTP_201_CREATED,
        )


class LoginTokenView(ObtainAuthToken):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AnonRateThrottle]


class LogoutTokenView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response({"detail": "توکن دسترسی با موفقیت باطل شد."}, status=status.HTTP_200_OK)


class OrderViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderReadSerializer
    pagination_class = StandardResultsSetPagination
    throttle_classes = [UserRateThrottle]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items").order_by("-created_at")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page if page is not None else queryset, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        import uuid
        try:
            order_number = uuid.UUID(str(pk))
        except (TypeError, ValueError, AttributeError):
            raise NotFound("سفارش موردنظر پیدا نشد.")
        order = get_object_or_404(self.get_queryset(), number=order_number)
        return Response(self.get_serializer(order).data)

    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            order = create_order_from_items(
                user=request.user,
                checkout_data={
                    "full_name": data["full_name"],
                    "phone": data["phone"],
                    "address": data["address"],
                },
                items=data["items"],
            )
        except StockError as exc:
            raise ValidationError({"items": [str(exc)]}) from exc
        order = self.get_queryset().get(pk=order.pk)
        return Response(OrderReadSerializer(order, context={"request": request}).data, status=status.HTTP_201_CREATED)
