from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Item
from .serializers import ItemSerializer, RegisterSerializer


@ensure_csrf_cookie
def home(request):
    """Render the main single-page frontend for testing all 5 authentication types."""
    return render(request, "index.html")


class RegisterView(APIView):
    """Public endpoint to create a new Django user stored in SQLite."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": f"User '{user.username}' created successfully.",
                "user": {"id": user.id, "username": user.username, "email": user.email},
            },
            status=status.HTTP_201_CREATED,
        )


class AllItemsOverviewView(APIView):
    """Read-only overview of all items stored in db.sqlite3 across all auth apps."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        items = Item.objects.select_related("owner").all()
        counts = {key: 0 for key, _ in Item.AUTH_TYPE_CHOICES}
        for item in items:
            counts[item.auth_type] = counts.get(item.auth_type, 0) + 1
        return Response(
            {
                "total": items.count(),
                "counts": counts,
                "items": ItemSerializer(items, many=True).data,
            }
        )
