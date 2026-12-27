from django.urls import path

from .views import (
    SessionItemDetailView,
    SessionItemListCreateView,
    SessionLoginView,
    SessionLogoutView,
    SessionWhoAmIView,
)

urlpatterns = [
    path("login/", SessionLoginView.as_view(), name="session-login"),
    path("logout/", SessionLogoutView.as_view(), name="session-logout"),
    path("whoami/", SessionWhoAmIView.as_view(), name="session-whoami"),
    path("items/", SessionItemListCreateView.as_view(), name="session-items"),
    path("items/<int:pk>/", SessionItemDetailView.as_view(), name="session-item-detail"),
]
