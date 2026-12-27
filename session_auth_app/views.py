from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Item
from core.serializers import ItemSerializer


class SessionLoginView(APIView):
    """Create a server-side session stored in SQLite (django_session) and set session cookie."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @method_decorator(ensure_csrf_cookie)
    def post(self, request):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "")
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        login(request, user)
        return Response(
            {
                "message": f"Session started for '{user.username}'.",
                "user": {"id": user.id, "username": user.username},
                "session_key_preview": (request.session.session_key or "")[:10] + "...",
            }
        )


class SessionLogoutView(APIView):
    """Clear the active Django session (requires SessionAuthentication + CSRF token)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        username = request.user.username
        logout(request)
        return Response({"message": f"Session ended for '{username}'."})


class SessionWhoAmIView(APIView):
    """Check if the browser currently holds a valid Django session."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]

    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        if request.user.is_authenticated:
            return Response(
                {
                    "authenticated": True,
                    "username": request.user.username,
                    "session_key_preview": (request.session.session_key or "")[:10] + "...",
                }
            )
        return Response({"authenticated": False, "username": None})


class SessionItemListCreateView(APIView):
    """SESSION AUTHENTICATION: Requires valid session cookie (+ X-CSRFToken on unsafe methods)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = Item.objects.filter(auth_type="session").select_related("owner")
        return Response(
            {
                "auth_mode": "Session Authentication (Cookie + CSRF)",
                "authenticated_as": request.user.username,
                "items": ItemSerializer(items, many=True).data,
            }
        )

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(owner=request.user, auth_type="session")
        return Response(
            {
                "message": "Item added using Session Authentication.",
                "authenticated_as": request.user.username,
                "item": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SessionItemDetailView(APIView):
    """View or delete a single item using Session Authentication."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="session")
        return Response(ItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="session")
        title = item.title
        item.delete()
        return Response(
            {
                "message": f"Deleted '{title}' using Session Authentication.",
                "authenticated_as": request.user.username,
            },
            status=status.HTTP_200_OK,
        )
