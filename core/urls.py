from django.urls import path

from .views import AllItemsOverviewView, RegisterView, home

urlpatterns = [
    path("", home, name="home"),
    path("api/register/", RegisterView.as_view(), name="api-register"),
    path("api/overview/", AllItemsOverviewView.as_view(), name="api-overview"),
]
