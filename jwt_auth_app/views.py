from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Item
from core.serializers import ItemSerializer


class JWTItemListCreateView(APIView):
    """JWT AUTHENTICATION: Requires header 'Authorization: Bearer <access_token>'."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = Item.objects.filter(auth_type="jwt").select_related("owner")
        return Response(
            {
                "auth_mode": "JWT Authentication (SimpleJWT Bearer)",
                "authenticated_as": request.user.username,
                "items": ItemSerializer(items, many=True).data,
            }
        )

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(owner=request.user, auth_type="jwt")
        return Response(
            {
                "message": "Item added using JWT Authentication.",
                "authenticated_as": request.user.username,
                "item": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class JWTItemDetailView(APIView):
    """View or delete a single item using JWT Authentication."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="jwt")
        return Response(ItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="jwt")
        title = item.title
        item.delete()
        return Response(
            {
                "message": f"Deleted '{title}' using JWT Authentication.",
                "authenticated_as": request.user.username,
            },
            status=status.HTTP_200_OK,
        )
