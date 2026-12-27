from django.apps import AppConfig


class ViewSpecificAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "view_specific_app"
