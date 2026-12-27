from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Item(models.Model):
    AUTH_TYPE_CHOICES = [
        ("global_basic", "Global Basic Auth"),
        ("view_specific", "View-Specific Auth"),
        ("token", "Token Auth"),
        ("session", "Session Auth"),
        ("jwt", "JWT Auth"),
    ]

    title = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    auth_type = models.CharField(max_length=30, choices=AUTH_TYPE_CHOICES)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="items")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"[{self.auth_type}] {self.title} ({self.owner.username})"
