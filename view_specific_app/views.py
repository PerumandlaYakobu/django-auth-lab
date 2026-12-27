from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import BasicAuthentication, SessionAuthentication, TokenAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Item
from core.serializers import ItemSerializer


class PublicStatusView(APIView):
    """
    VIEW-SPECIFIC OVERRIDE #1: Public endpoint (No Auth)
    Explicitly overrides global BasicAuthentication with empty authentication_classes
    and AllowAny permission.
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "auth_mode": "View-Specific Override (Public / AllowAny)",
                "message": "No authentication required on this view, even though global default is BasicAuthentication!",
                "rules": {
                    "GET /api/view-specific/public/": "AllowAny (no auth)",
                    "GET /api/view-specific/items/": "AllowAny (read-only)",
                    "POST /api/view-specific/items/": "SessionAuthentication OR BasicAuthentication",
                    "DELETE /api/view-specific/items/<id>/": "TokenAuthentication OR JWTAuthentication",
                },
            }
        )


class ViewSpecificItemListCreateView(APIView):
    """
    VIEW-SPECIFIC OVERRIDE #2: Session OR Basic Auth to create; anyone can read.
    Overrides global BasicAuthentication + IsAuthenticated.
    """

    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request):
        items = Item.objects.filter(auth_type="view_specific").select_related("owner")
        user_label = request.user.username if request.user.is_authenticated else "Anonymous"
        return Response(
            {
                "auth_mode": "View-Specific (GET: Public | POST: Session or Basic)",
                "authenticated_as": user_label,
                "items": ItemSerializer(items, many=True).data,
            }
        )

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(owner=request.user, auth_type="view_specific")
        auth_class = request.successful_authenticator.__class__.__name__
        return Response(
            {
                "message": f"Item added using View-Specific Auth ({auth_class}).",
                "authenticated_as": request.user.username,
                "authenticator_used": auth_class,
                "item": ItemSerializer(item).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ViewSpecificItemDetailView(APIView):
    """
    VIEW-SPECIFIC OVERRIDE #3: Token OR JWT Auth ONLY for detail/delete.
    BasicAuth and SessionAuth are NOT accepted here!
    """

    authentication_classes = [TokenAuthentication, JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="view_specific")
        return Response(ItemSerializer(item).data)

    def delete(self, request, pk):
        item = get_object_or_404(Item, pk=pk, auth_type="view_specific")
        title = item.title
        auth_class = request.successful_authenticator.__class__.__name__
        item.delete()
        return Response(
            {
                "message": f"Deleted '{title}' using View-Specific Auth ({auth_class}).",
                "authenticated_as": request.user.username,
                "authenticator_used": auth_class,
            },
            status=status.HTTP_200_OK,
        )
