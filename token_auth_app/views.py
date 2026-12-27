from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Item
from core.serializers import ItemSerializer


class ObtainAuthTokenView(APIView):
    """Exchange username & password for a DRF Token stored in SQLite (authtoken_token)."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "")
        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, created = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "created": created,
                "user": {"id": user.id, "username": user.username},
                "header_format": f"Authorization: Token {token.key}",
            }
        )


class RevokeAuthTokenView(APIView):
    """Delete the current user's Token from SQLite."""

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response({"message": f"Token revoked for '{request.user.username}'."})


class TokenItemListCreateView(APIView):
    """TOKEN AUTHENTICATION: Requires header 'Authorization: Token <key>'."""

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = Item.objects.filter(auth_type="token").select_related("owner")
        return Response(
            {
                "auth_mode": "Token Authentication (DRF authtoken)",
                "authenticated_as": request.user.username,
                "items": ItemSerializer(items, many=True).data,
            }
        )

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(owner=request.user, auth_type="token")
        return Response(
            {
                "message": "Item added using Token Authentication.",
                "authenticated_as": request.user.username,
                "item": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class TokenItemDetailView(APIView):
    """View or delete a single item using Token Authentication."""

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="token")
        return Response(ItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="token")
        title = item.title
        item.delete()
        return Response(
            {
                "message": f"Deleted '{title}' using Token Authentication.",
                "authenticated_as": request.user.username,
            },
            status=status.HTTP_200_OK,
        )
