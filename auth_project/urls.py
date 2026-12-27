from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Frontend & shared endpoints (register, all-items overview)
    path("", include("core.urls")),
    # 1. Global Basic Authentication (inherits REST_FRAMEWORK global settings)
    path("api/basic/", include("basic_auth_app.urls")),
    # 2. View-Specific Authentication (overrides auth classes per view/method)
    path("api/view-specific/", include("view_specific_app.urls")),
    # 3. Token Authentication (DRF authtoken)
    path("api/token/", include("token_auth_app.urls")),
    # 4. Session Authentication (Django session cookie + CSRF)
    path("api/session/", include("session_auth_app.urls")),
    # 5. JWT Authentication (SimpleJWT Bearer access + refresh tokens)
    path("api/jwt/", include("jwt_auth_app.urls")),
]
