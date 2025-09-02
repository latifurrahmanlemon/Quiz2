from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from employees.views import health_check, visualization_page

urlpatterns = [
    path("admin/", admin.site.urls),
    # Web pages
    path("", include(("hr.urls", "hr"), namespace="hr")),
    # Versioned API
    path("api/v1/", include(("employees.urls", "employees"), namespace="v1")),
    # Auth (versioned)
    path("api/v1/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/v1/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Health
    path("health/", health_check, name="health-check"),
    # Schema + Swagger (global)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Simple visualization page
    path("viz/", visualization_page, name="viz"),
]
