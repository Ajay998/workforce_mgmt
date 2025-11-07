# Import Django URL routing utilities
from django.urls import path, include
# Import REST Framework router for ViewSet registration
from rest_framework.routers import DefaultRouter
# Import JWT views for token operations
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
# Import views from accounts app
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    VerifyEmailView,
    ResendVerificationEmailView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    ChangePasswordView,
    UserProfileView,
    UserViewSet
)

# Create a router instance for ViewSet registration
router = DefaultRouter()
# Register UserViewSet with the router (creates /users/ endpoints)
router.register(r'users', UserViewSet, basename='user')

# Define the app name for namespacing URLs
app_name = 'accounts'

# Define URL patterns for accounts app
urlpatterns = [
    # Authentication endpoints
    # POST /api/accounts/auth/register/ - User registration
    path('auth/register/', RegisterView.as_view(), name='register'),
    
    # POST /api/accounts/auth/login/ - User login (returns JWT tokens)
    path('auth/login/', LoginView.as_view(), name='login'),
    
    # POST /api/accounts/auth/logout/ - User logout (blacklist refresh token)
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    
    # POST /api/accounts/auth/token/refresh/ - Refresh access token using refresh token
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # POST /api/accounts/auth/token/verify/ - Verify if token is valid
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    
    # Email verification endpoints
    # POST /api/accounts/auth/verify-email/ - Verify email with token
    path('auth/verify-email/', VerifyEmailView.as_view(), name='verify_email'),
    
    # POST /api/accounts/auth/resend-verification/ - Resend verification email
    path('auth/resend-verification/', ResendVerificationEmailView.as_view(), name='resend_verification'),
    
    # Password management endpoints
    # POST /api/accounts/auth/password-reset/ - Request password reset (sends email)
    path('auth/password-reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    
    # POST /api/accounts/auth/password-reset-confirm/ - Confirm password reset with token
    path('auth/password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # POST /api/accounts/auth/change-password/ - Change password (requires authentication)
    path('auth/change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # User profile endpoints
    # GET/PUT /api/accounts/profile/ - Get or update current user profile
    path('profile/', UserProfileView.as_view(), name='profile'),
    
    # Include router URLs for UserViewSet
    # Provides the following endpoints:
    # GET /api/accounts/users/ - List all users (admin only)
    # POST /api/accounts/users/ - Create user (admin only)
    # GET /api/accounts/users/{id}/ - Retrieve user details (admin only)
    # PUT/PATCH /api/accounts/users/{id}/ - Update user (admin only)
    # DELETE /api/accounts/users/{id}/ - Delete user (admin only)
    # POST /api/accounts/users/{id}/activate/ - Activate user (admin only)
    # POST /api/accounts/users/{id}/deactivate/ - Deactivate user (admin only)
    path('', include(router.urls)),
]
