from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Item
from core.serializers import ItemSerializer


class BasicAuthItemListCreateView(APIView):
    """
    GLOBAL BASIC AUTHENTICATION
    Notice: authentication_classes and permission_classes are NOT defined here.
    This view inherits directly from settings.REST_FRAMEWORK:
      - DEFAULT_AUTHENTICATION_CLASSES = [BasicAuthentication]
      - DEFAULT_PERMISSION_CLASSES = [IsAuthenticated]
    """

    def get(self, request):
        items = Item.objects.filter(auth_type="global_basic").select_related("owner")
        return Response(
            {
                "auth_mode": "Global Basic Authentication",
                "authenticated_as": request.user.username,
                "items": ItemSerializer(items, many=True).data,
            }
        )

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(owner=request.user, auth_type="global_basic")
        return Response(
            {
                "message": "Item added using Global Basic Authentication.",
                "authenticated_as": request.user.username,
                "item": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class BasicAuthItemDetailView(APIView):
    """Delete or view a single item using inherited Global Basic Authentication."""

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="global_basic")
        return Response(ItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="global_basic")
        title = item.title
        item.delete()
        return Response(
            {
                "message": f"Deleted '{title}' using Global Basic Authentication.",
                "authenticated_as": request.user.username,
            },
            status=status.HTTP_200_OK,
        )
