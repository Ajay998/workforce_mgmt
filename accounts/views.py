# Import Django REST Framework views and viewsets
from rest_framework import status, generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
# Import JWT token classes
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
# Import Django authentication
from django.contrib.auth import get_user_model
# Import serializers
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    EmailVerificationSerializer
)
# Import custom permissions
from .permissions import IsAdminUser, IsOwnerOrAdmin
# Import Celery tasks
from .tasks import send_verification_email, send_password_reset_email, send_welcome_email
# Import logging
import logging

# Get the custom User model
User = get_user_model()
# Get logger for this module
logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    """
    API view for user registration
    POST /api/accounts/auth/register/
    Creates new user account and sends verification email
    """
    
    # Set queryset to all users
    queryset = User.objects.all()
    # Set serializer class for registration
    serializer_class = RegisterSerializer
    # Allow any user (authenticated or not) to access this endpoint
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        """
        Handle POST request to create new user
        Creates user and triggers verification email task
        """
        # Use the serializer to validate and create user
        serializer = self.get_serializer(data=request.data)
        # Validate the data
        serializer.is_valid(raise_exception=True)
        # Create the user
        user = serializer.save()
        
        # Trigger Celery task to send verification email asynchronously
        send_verification_email.delay(user.id)
        
        # Prepare response data
        response_data = {
            'user': UserSerializer(user).data,
            'message': 'Registration successful! Please check your email to verify your account.'
        }
        
        # Log successful registration
        logger.info(f"New user registered: {user.username} ({user.email})")
        
        # Return response with created status
        return Response(response_data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """
    API view for user login
    POST /api/accounts/auth/login/
    Authenticates user and returns JWT tokens
    """
    
    # Allow any user to access login endpoint
    permission_classes = [AllowAny]
    # Set serializer class for login
    serializer_class = LoginSerializer
    
    def post(self, request):
        """
        Handle POST request for user login
        Validates credentials and returns access/refresh tokens
        """
        # Create serializer with request data
        serializer = self.serializer_class(data=request.data)
        # Validate the credentials
        serializer.is_valid(raise_exception=True)
        
        # Get authenticated user from validated data
        user = serializer.validated_data['user']
        
        # Generate JWT refresh token for the user
        refresh = RefreshToken.for_user(user)
        
        # Prepare response data with user info and tokens
        response_data = {
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),  # Refresh token (long-lived)
                'access': str(refresh.access_token),  # Access token (short-lived)
            },
            'message': 'Login successful!'
        }
        
        # Log successful login
        logger.info(f"User logged in: {user.username}")
        
        # Return response with user data and tokens
        return Response(response_data, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """
    API view for user logout
    POST /api/accounts/auth/logout/
    Blacklists the refresh token to prevent reuse
    """
    
    # Require authentication to logout
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Handle POST request for user logout
        Blacklists the refresh token
        """
        try:
            # Get refresh token from request data
            refresh_token = request.data.get('refresh')
            
            # Check if refresh token is provided
            if not refresh_token:
                return Response(
                    {'error': 'Refresh token is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create RefreshToken instance
            token = RefreshToken(refresh_token)
            # Blacklist the token (requires 'rest_framework_simplejwt.token_blacklist' in INSTALLED_APPS)
            token.blacklist()
            
            # Log successful logout
            logger.info(f"User logged out: {request.user.username}")
            
            # Return success response
            return Response(
                {'message': 'Logout successful!'},
                status=status.HTTP_200_OK
            )
        
        except Exception as e:
            # Log the error
            logger.error(f"Error during logout: {str(e)}")
            # Return error response
            return Response(
                {'error': 'Invalid token or token already blacklisted'},
                status=status.HTTP_400_BAD_REQUEST
            )


class VerifyEmailView(APIView):
    """
    API view for email verification
    POST /api/accounts/auth/verify-email/
    Verifies user email with token from email
    """
    
    # Allow any user to verify email
    permission_classes = [AllowAny]
    # Set serializer class
    serializer_class = EmailVerificationSerializer
    
    def post(self, request):
        """
        Handle POST request for email verification
        Validates token and marks email as verified
        """
        # Create serializer with request data
        serializer = self.serializer_class(data=request.data)
        # Validate the token
        serializer.is_valid(raise_exception=True)
        # Mark email as verified
        user = serializer.save()
        
        # Trigger welcome email task
        send_welcome_email.delay(user.id)
        
        # Log successful verification
        logger.info(f"Email verified for user: {user.username}")
        
        # Return success response
        return Response(
            {
                'message': 'Email verified successfully! You can now log in.',
                'user': UserSerializer(user).data
            },
            status=status.HTTP_200_OK
        )


class ResendVerificationEmailView(APIView):
    """
    API view to resend verification email
    POST /api/accounts/auth/resend-verification/
    Sends new verification email to user
    """
    
    # Require authentication
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Handle POST request to resend verification email
        """
        # Get the current user
        user = request.user
        
        # Check if email is already verified
        if user.is_email_verified:
            return Response(
                {'message': 'Email is already verified.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger verification email task
        send_verification_email.delay(user.id)
        
        # Log resend request
        logger.info(f"Verification email resent to: {user.email}")
        
        # Return success response
        return Response(
            {'message': 'Verification email sent! Please check your inbox.'},
            status=status.HTTP_200_OK
        )


class PasswordResetRequestView(APIView):
    """
    API view to request password reset
    POST /api/accounts/auth/password-reset/
    Sends password reset email to user
    """
    
    # Allow any user to request password reset
    permission_classes = [AllowAny]
    # Set serializer class
    serializer_class = PasswordResetRequestSerializer
    
    def post(self, request):
        """
        Handle POST request for password reset
        Validates email and sends reset link
        """
        # Create serializer with request data
        serializer = self.serializer_class(data=request.data)
        # Validate the email
        serializer.is_valid(raise_exception=True)
        
        # Get user by email
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)
        
        # Trigger password reset email task
        send_password_reset_email.delay(user.id)
        
        # Log password reset request
        logger.info(f"Password reset requested for: {email}")
        
        # Return success response (don't reveal if email exists)
        return Response(
            {'message': 'If an account exists with this email, a password reset link has been sent.'},
            status=status.HTTP_200_OK
        )


class PasswordResetConfirmView(APIView):
    """
    API view to confirm password reset
    POST /api/accounts/auth/password-reset-confirm/
    Validates token and sets new password
    """
    
    # Allow any user to reset password with valid token
    permission_classes = [AllowAny]
    # Set serializer class
    serializer_class = PasswordResetConfirmSerializer
    
    def post(self, request):
        """
        Handle POST request to confirm password reset
        Validates token and updates password
        """
        # Create serializer with request data
        serializer = self.serializer_class(data=request.data)
        # Validate the token and new password
        serializer.is_valid(raise_exception=True)
        # Reset the password
        user = serializer.save()
        
        # Log successful password reset
        logger.info(f"Password reset completed for: {user.username}")
        
        # Return success response
        return Response(
            {'message': 'Password reset successful! You can now log in with your new password.'},
            status=status.HTTP_200_OK
        )


class ChangePasswordView(APIView):
    """
    API view for authenticated users to change password
    POST /api/accounts/auth/change-password/
    Requires old password and sets new password
    """
    
    # Require authentication
    permission_classes = [IsAuthenticated]
    # Set serializer class
    serializer_class = ChangePasswordSerializer
    
    def post(self, request):
        """
        Handle POST request to change password
        Validates old password and sets new password
        """
        # Create serializer with request data and context
        serializer = self.serializer_class(
            data=request.data,
            context={'request': request}
        )
        # Validate old and new passwords
        serializer.is_valid(raise_exception=True)
        # Change the password
        serializer.save()
        
        # Log password change
        logger.info(f"Password changed for user: {request.user.username}")
        
        # Return success response
        return Response(
            {'message': 'Password changed successfully!'},
            status=status.HTTP_200_OK
        )


class UserProfileView(APIView):
    """
    API view to get and update user profile
    GET/PUT /api/accounts/profile/
    Returns or updates current user's profile
    """
    
    # Require authentication
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Handle GET request to retrieve user profile
        """
        # Get current user
        user = request.user
        # Serialize user data
        serializer = UserSerializer(user)
        # Return user data
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        """
        Handle PUT request to update user profile
        """
        # Get current user
        user = request.user
        # Create serializer with user instance and request data
        serializer = UserSerializer(
            user,
            data=request.data,
            partial=True  # Allow partial updates
        )
        # Validate the data
        serializer.is_valid(raise_exception=True)
        # Save the updates
        serializer.save()
        
        # Log profile update
        logger.info(f"Profile updated for user: {user.username}")
        
        # Return updated user data
        return Response(
            {
                'message': 'Profile updated successfully!',
                'user': serializer.data
            },
            status=status.HTTP_200_OK
        )


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for User CRUD operations
    Provides list, retrieve, create, update, delete operations
    Only admins can access this viewset
    """
    
    # Set queryset to all users ordered by date joined
    queryset = User.objects.all().order_by('-date_joined')
    # Set serializer class
    serializer_class = UserSerializer
    # Only admins can access user management
    permission_classes = [IsAuthenticated, IsAdminUser]
    # Enable filtering, searching, and ordering
    filterset_fields = ['role', 'is_active', 'is_email_verified']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['date_joined', 'username', 'email']
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """
        Custom action to activate a user account
        POST /api/accounts/users/{id}/activate/
        """
        # Get the user object
        user = self.get_object()
        # Activate the user
        user.is_active = True
        # Save the user
        user.save()
        
        # Log activation
        logger.info(f"User activated: {user.username} by {request.user.username}")
        
        # Return success response
        return Response(
            {
                'message': f'User {user.username} has been activated.',
                'user': UserSerializer(user).data
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """
        Custom action to deactivate a user account
        POST /api/accounts/users/{id}/deactivate/
        """
        # Get the user object
        user = self.get_object()
        # Deactivate the user
        user.is_active = False
        # Save the user
        user.save()
        
        # Log deactivation
        logger.info(f"User deactivated: {user.username} by {request.user.username}")
        
        # Return success response
        return Response(
            {
                'message': f'User {user.username} has been deactivated.',
                'user': UserSerializer(user).data
            },
            status=status.HTTP_200_OK
        )
