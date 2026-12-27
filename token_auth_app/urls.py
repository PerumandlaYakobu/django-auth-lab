from django.urls import path

from .views import (
    ObtainAuthTokenView,
    RevokeAuthTokenView,
    TokenItemDetailView,
    TokenItemListCreateView,
)

# MY URL

urlpatterns = [
    path("login/", ObtainAuthTokenView.as_view(), name="token-login"),
    path("logout/", RevokeAuthTokenView.as_view(), name="token-logout"),
    path("items/", TokenItemListCreateView.as_view(), name="token-items"),
    path("items/<int:pk>/", TokenItemDetailView.as_view(), name="token-item-detail"),
]
