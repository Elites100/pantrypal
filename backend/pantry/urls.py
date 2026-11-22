from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    MealSuggestionsView,
    PantryItemViewSet,
    RegisterView,
    ShoppingListViewSet,
)

router = DefaultRouter()
router.register("pantry", PantryItemViewSet, basename="pantry")
router.register("shopping-list", ShoppingListViewSet, basename="shopping-list")

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("meals/", MealSuggestionsView.as_view(), name="meals"),
    path("", include(router.urls)),
]
