from datetime import date, timedelta

from django.db import transaction
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import PantryItemFilter
from .models import PantryItem, ShoppingListItem
from .recipes import suggest_meals
from .serializers import (
    PantryItemSerializer,
    RegisterSerializer,
    ShoppingListItemSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class PantryItemViewSet(viewsets.ModelViewSet):
    serializer_class = PantryItemSerializer
    filterset_class = PantryItemFilter
    search_fields = ["name", "notes"]
    ordering_fields = ["expiration_date", "name", "created_at", "category"]

    def get_queryset(self):
        # Every query is scoped to the logged-in user: users can never see each other's data.
        return PantryItem.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["get"])
    def expiring(self, request):
        """Dashboard feed: expired + expiring within ?days= (default 7)."""
        days = int(request.query_params.get("days", 7))
        today = date.today()
        qs = self.get_queryset().filter(
            expiration_date__isnull=False,
            expiration_date__lte=today + timedelta(days=days),
        )
        return Response(PantryItemSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        today = date.today()
        qs = self.get_queryset()
        return Response(
            {
                "total": qs.count(),
                "expired": qs.filter(expiration_date__lt=today).count(),
                "expiring_soon": qs.filter(
                    expiration_date__gte=today, expiration_date__lte=today + timedelta(days=3)
                ).count(),
                "fresh": qs.filter(expiration_date__gt=today + timedelta(days=3)).count(),
                "no_date": qs.filter(expiration_date__isnull=True).count(),
            }
        )


class ShoppingListViewSet(viewsets.ModelViewSet):
    serializer_class = ShoppingListItemSerializer
    search_fields = ["name"]

    def get_queryset(self):
        return ShoppingListItem.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["post"], url_path="move-checked")
    def move_checked(self, request):
        """Move every checked shopping item into the pantry and remove it from the list."""
        checked = list(self.get_queryset().filter(checked=True))
        with transaction.atomic():
            created = PantryItem.objects.bulk_create(
                [
                    PantryItem(
                        owner=request.user,
                        name=i.name,
                        quantity=i.quantity,
                        unit=i.unit,
                        category=i.category,
                    )
                    for i in checked
                ]
            )
            ShoppingListItem.objects.filter(pk__in=[i.pk for i in checked]).delete()
        return Response({"moved": len(created)}, status=status.HTTP_200_OK)


class MealSuggestionsView(APIView):
    def get(self, request):
        items = PantryItem.objects.filter(owner=request.user)
        return Response(suggest_meals(items))
