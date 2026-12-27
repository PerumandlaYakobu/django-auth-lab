from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from .views import JWTItemDetailView, JWTItemListCreateView

urlpatterns = [
    path("token/", TokenObtainPairView.as_view(), name="jwt-token-obtain"),
    path("token/refresh/", TokenRefreshView.as_view(), name="jwt-token-refresh"),
    path("token/verify/", TokenVerifyView.as_view(), name="jwt-token-verify"),
    path("items/", JWTItemListCreateView.as_view(), name="jwt-items"),
    path("items/<int:pk>/", JWTItemDetailView.as_view(), name="jwt-item-detail"),
]
