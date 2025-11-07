"""
URL configuration for workforce_mgmt project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# Import Django admin module
from django.contrib import admin
# Import path and include for URL routing
from django.urls import path, include
# Import settings to access configuration variables
from django.conf import settings
# Import static file serving utilities
from django.conf.urls.static import static
# Import drf-yasg for Swagger documentation
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Configure Swagger/OpenAPI schema view for API documentation
schema_view = get_schema_view(
    # Define OpenAPI info
    openapi.Info(
        title="Workforce Management System API",  # API title
        default_version='v1',  # API version
        description="Complete REST API for Workforce Management System with JWT Authentication",  # API description
        terms_of_service="https://www.example.com/terms/",  # Terms of service URL
        contact=openapi.Contact(email="admin@workforce.com"),  # Contact email
        license=openapi.License(name="MIT License"),  # License type
    ),
    public=True,  # Make documentation publicly accessible
    permission_classes=[permissions.AllowAny],  # Allow anyone to view docs
)

# Define URL patterns for the project
urlpatterns = [
    # Django admin panel
    path('admin/', admin.site.urls),
    
    # API endpoints
    # Accounts app endpoints (auth, users, profile)
    path('api/accounts/', include('accounts.urls')),
    
    # Swagger documentation endpoints
    # Swagger UI at /swagger/
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    # ReDoc UI at /redoc/
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    # JSON schema at /swagger.json
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
]

# Serve media files in development mode
if settings.DEBUG:
    # Add URL pattern to serve media files (user uploads)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Add URL pattern to serve static files (CSS, JS, images)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

