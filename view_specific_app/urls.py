from django.urls import path

from .views import (
    PublicStatusView,
    ViewSpecificItemDetailView,
    ViewSpecificItemListCreateView,
)

urlpatterns = [
    path("public/", PublicStatusView.as_view(), name="view-specific-public"),
    path("items/", ViewSpecificItemListCreateView.as_view(), name="view-specific-items"),
    path("items/<int:pk>/", ViewSpecificItemDetailView.as_view(), name="view-specific-item-detail"),
]
