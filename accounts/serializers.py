# Import Django REST Framework serializers module for creating API serializers
from rest_framework import serializers
# Import Django's built-in User model for authentication
from django.contrib.auth import authenticate
# Import password validation utilities to enforce strong passwords
from django.contrib.auth.password_validation import validate_password
# Import get_user_model to get the custom User model dynamically
from django.contrib.auth import get_user_model
# Import token models for email verification and password reset
from .models import EmailVerificationToken, PasswordResetToken
# Import timezone utilities for handling datetime operations
from django.utils import timezone
# Import timedelta for calculating token expiration
from datetime import timedelta

# Get the custom User model (defined in accounts/models.py)
User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model - used to serialize user data for API responses
    This serializer exposes safe user information without sensitive data
    """
    
    # Define a read-only field to display the user's role as human-readable text
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    # Define a read-only field to show if user is an admin
    is_admin = serializers.BooleanField(read_only=True)
    # Define a read-only field to show if user is a manager
    is_manager = serializers.BooleanField(read_only=True)
    # Define a read-only field to show if user is an employee
    is_employee = serializers.BooleanField(read_only=True)
    
    class Meta:
        # Specify the model this serializer is for
        model = User
        # Define which fields to include in the serialized output
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'role_display', 'phone_number', 'is_email_verified',
            'profile_picture', 'is_active', 'is_admin', 'is_manager',
            'is_employee', 'date_joined', 'last_login'
        ]
        # Define fields that should be read-only (not editable via API)
        read_only_fields = ['id', 'date_joined', 'last_login', 'is_email_verified']


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration - handles new user signup
    Includes password confirmation and validation
    """
    
    # Define password field with write-only access (won't be returned in responses)
    password = serializers.CharField(
        write_only=True,  # Password won't be included in API responses
        required=True,  # Password is mandatory
        validators=[validate_password],  # Apply Django's password validation rules
        style={'input_type': 'password'}  # Render as password input in browsable API
    )
    # Define password confirmation field for validation
    password_confirm = serializers.CharField(
        write_only=True,  # Confirmation won't be returned in responses
        required=True,  # Confirmation is mandatory
        style={'input_type': 'password'}  # Render as password input
    )
    
    class Meta:
        # Specify the User model for this serializer
        model = User
        # Define fields to include in registration
        fields = [
            'id', 'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone_number', 'role'
        ]
        # Define extra keyword arguments for fields
        extra_kwargs = {
            'first_name': {'required': True},  # Make first name mandatory
            'last_name': {'required': True},  # Make last name mandatory
            'email': {'required': True},  # Make email mandatory
        }
    
    def validate(self, attrs):
        """
        Validate the registration data
        Ensures passwords match and email is unique
        """
        # Check if both passwords match
        if attrs['password'] != attrs['password_confirm']:
            # Raise validation error if passwords don't match
            raise serializers.ValidationError({
                "password": "Password fields didn't match."
            })
        
        # Check if email already exists in database
        if User.objects.filter(email=attrs['email']).exists():
            # Raise validation error if email is already registered
            raise serializers.ValidationError({
                "email": "A user with this email already exists."
            })
        
        # Return validated data if all checks pass
        return attrs
    
    def create(self, validated_data):
        """
        Create a new user with the validated data
        Removes password_confirm and creates user with hashed password
        """
        # Remove password_confirm from validated data (not needed for user creation)
        validated_data.pop('password_confirm')
        
        # Create new user with create_user method (hashes password automatically)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            phone_number=validated_data.get('phone_number', ''),
            role=validated_data.get('role', 'EMPLOYEE'),  # Default role is EMPLOYEE
        )
        
        # Return the created user instance
        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login - handles authentication
    Accepts username/email and password, returns user data and tokens
    """
    
    # Define username field (can be username or email)
    username = serializers.CharField(required=True)
    # Define password field with write-only access
    password = serializers.CharField(
        required=True,
        write_only=True,  # Password won't be returned in response
        style={'input_type': 'password'}  # Render as password input
    )
    
    def validate(self, attrs):
        """
        Validate login credentials
        Authenticates user with username/email and password
        """
        # Get username and password from validated data
        username = attrs.get('username')
        password = attrs.get('password')
        
        # Initialize user variable
        user = None
        
        # Try to find user by username first
        if username:
            # Check if input is an email address (contains @)
            if '@' in username:
                # Try to get user by email
                try:
                    user_obj = User.objects.get(email=username)
                    username = user_obj.username  # Get username for authentication
                except User.DoesNotExist:
                    pass  # User not found, will be handled below
        
        # Authenticate user with username and password
        user = authenticate(username=username, password=password)
        
        # Check if authentication failed
        if not user:
            # Raise validation error if credentials are invalid
            raise serializers.ValidationError({
                "detail": "Invalid username/email or password."
            })
        
        # Check if user account is active
        if not user.is_active:
            # Raise validation error if account is deactivated
            raise serializers.ValidationError({
                "detail": "User account is deactivated."
            })
        
        # Add authenticated user to validated data
        attrs['user'] = user
        # Return validated data with user instance
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing password for authenticated users
    Requires old password and validates new password
    """
    
    # Define old password field for verification
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    # Define new password field with validation
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],  # Apply password validation rules
        style={'input_type': 'password'}
    )
    # Define new password confirmation field
    new_password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate_old_password(self, value):
        """
        Validate that the old password is correct
        """
        # Get the current user from context
        user = self.context['request'].user
        # Check if old password is correct
        if not user.check_password(value):
            # Raise validation error if old password is incorrect
            raise serializers.ValidationError("Old password is incorrect.")
        # Return the validated old password
        return value
    
    def validate(self, attrs):
        """
        Validate that new passwords match
        """
        # Check if new passwords match
        if attrs['new_password'] != attrs['new_password_confirm']:
            # Raise validation error if passwords don't match
            raise serializers.ValidationError({
                "new_password": "Password fields didn't match."
            })
        # Return validated data
        return attrs
    
    def save(self, **kwargs):
        """
        Update user's password with the new password
        """
        # Get the current user from context
        user = self.context['request'].user
        # Set the new password (automatically hashes it)
        user.set_password(self.validated_data['new_password'])
        # Save the user instance to database
        user.save()
        # Return the updated user
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Serializer for requesting password reset
    Accepts email and sends reset token if user exists
    """
    
    # Define email field for password reset request
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        """
        Validate that the email exists in the system
        """
        # Try to get user by email
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            # Raise validation error if email not found
            raise serializers.ValidationError("No user found with this email address.")
        
        # Return the validated email
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Serializer for confirming password reset with token
    Validates token and sets new password
    """
    
    # Define token field from email
    token = serializers.CharField(required=True)
    # Define new password field with validation
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    # Define new password confirmation field
    new_password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate_token(self, value):
        """
        Validate that the reset token is valid and not expired
        """
        # Try to get the password reset token
        try:
            token_obj = PasswordResetToken.objects.get(token=value)
        except PasswordResetToken.DoesNotExist:
            # Raise validation error if token not found
            raise serializers.ValidationError("Invalid reset token.")
        
        # Check if token has already been used
        if token_obj.used:
            # Raise validation error if token already used
            raise serializers.ValidationError("This reset token has already been used.")
        
        # Check if token has expired
        if token_obj.expires_at < timezone.now():
            # Raise validation error if token expired
            raise serializers.ValidationError("Reset token has expired.")
        
        # Return the validated token
        return value
    
    def validate(self, attrs):
        """
        Validate that new passwords match
        """
        # Check if new passwords match
        if attrs['new_password'] != attrs['new_password_confirm']:
            # Raise validation error if passwords don't match
            raise serializers.ValidationError({
                "new_password": "Password fields didn't match."
            })
        # Return validated data
        return attrs
    
    def save(self, **kwargs):
        """
        Reset user's password and mark token as used
        """
        # Get the password reset token object
        token_obj = PasswordResetToken.objects.get(token=self.validated_data['token'])
        # Get the user associated with this token
        user = token_obj.user
        
        # Set the new password
        user.set_password(self.validated_data['new_password'])
        # Save the user instance
        user.save()
        
        # Mark token as used
        token_obj.used = True
        # Save the token instance
        token_obj.save()
        
        # Return the updated user
        return user


class EmailVerificationSerializer(serializers.Serializer):
    """
    Serializer for email verification
    Validates verification token and marks email as verified
    """
    
    # Define token field from verification email
    token = serializers.CharField(required=True)
    
    def validate_token(self, value):
        """
        Validate that the verification token is valid and not expired
        """
        # Try to get the email verification token
        try:
            token_obj = EmailVerificationToken.objects.get(token=value)
        except EmailVerificationToken.DoesNotExist:
            # Raise validation error if token not found
            raise serializers.ValidationError("Invalid verification token.")
        
        # Check if token has already been used
        if token_obj.used:
            # Raise validation error if token already used
            raise serializers.ValidationError("This verification token has already been used.")
        
        # Check if token has expired
        if token_obj.expires_at < timezone.now():
            # Raise validation error if token expired
            raise serializers.ValidationError("Verification token has expired.")
        
        # Return the validated token
        return value
    
    def save(self, **kwargs):
        """
        Verify user's email and mark token as used
        """
        # Get the email verification token object
        token_obj = EmailVerificationToken.objects.get(token=self.validated_data['token'])
        # Get the user associated with this token
        user = token_obj.user
        
        # Mark user's email as verified
        user.is_email_verified = True
        # Save the user instance
        user.save()
        
        # Mark token as used
        token_obj.used = True
        # Save the token instance
        token_obj.save()
        
        # Return the updated user
        return user
