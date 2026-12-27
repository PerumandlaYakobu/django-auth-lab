from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "auth_type", "owner", "created_at")
    list_filter = ("auth_type", "owner")
    search_fields = ("title", "description", "owner__username")
