from django.urls import path

from .views import BasicAuthItemDetailView, BasicAuthItemListCreateView

urlpatterns = [
    path("items/", BasicAuthItemListCreateView.as_view(), name="basic-items"),
    path("items/<int:pk>/", BasicAuthItemDetailView.as_view(), name="basic-item-detail"),
]
