# Import Django admin module for creating admin interfaces
from django.contrib import admin
# Import Django's built-in UserAdmin for customizing user admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
# Import get_user_model to get the custom User model
from django.contrib.auth import get_user_model
# Import the token models
from .models import EmailVerificationToken, PasswordResetToken

# Get the custom User model
User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin interface for User model
    Extends Django's built-in UserAdmin with custom fields
    """
    
    # Define columns to display in the user list view
    list_display = [
        'username', 'email', 'first_name', 'last_name',
        'role', 'is_email_verified', 'is_active', 'is_staff',
        'date_joined'
    ]
    
    # Define filters for the sidebar
    list_filter = [
        'role', 'is_active', 'is_staff', 'is_superuser',
        'is_email_verified', 'date_joined'
    ]
    
    # Define fields to search in the search box
    search_fields = [
        'username', 'email', 'first_name', 'last_name', 'phone_number'
    ]
    
    # Define fields to order by (default ordering)
    ordering = ['-date_joined']
    
    # Define fields to display in the user detail/edit form
    fieldsets = (
        # None means no title for this section
        (None, {
            'fields': ('username', 'password')
        }),
        # Personal info section
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number', 'profile_picture')
        }),
        # Role and permissions section
        ('Role & Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'is_email_verified')
        }),
        # Important dates section
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    
    # Define fields to display when adding a new user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),  # Make the form wider
            'fields': (
                'username', 'email', 'password1', 'password2',
                'first_name', 'last_name', 'role', 'phone_number'
            ),
        }),
    )
    
    # Define read-only fields (cannot be edited)
    readonly_fields = ['date_joined', 'last_login']
    
    # Enable filtering by date
    date_hierarchy = 'date_joined'
    
    # Number of users to display per page
    list_per_page = 25


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    """
    Admin interface for EmailVerificationToken model
    Displays verification tokens and their status
    """
    
    # Define columns to display in the list view
    list_display = [
        'user', 'token', 'verified', 'created_at', 'expires_at',
        'is_expired'
    ]
    
    # Define filters for the sidebar
    list_filter = ['verified', 'created_at', 'expires_at']
    
    # Define fields to search
    search_fields = ['user__username', 'user__email', 'token']
    
    # Define ordering
    ordering = ['-created_at']
    
    # Define read-only fields
    readonly_fields = ['user', 'token', 'created_at', 'expires_at']
    
    # Disable add permission (tokens are created programmatically)
    def has_add_permission(self, request):
        """
        Disable adding tokens through admin
        Tokens should only be created by the system
        """
        return False
    
    # Disable delete permission for used tokens (keep for audit trail)
    def has_delete_permission(self, request, obj=None):
        """
        Disable deleting used tokens
        Allow deleting unused/expired tokens only
        """
        if obj and obj.verified:
            return False
        return True
    
    def is_expired(self, obj):
        """
        Custom method to display if token is expired
        Shows a boolean icon in the admin list
        """
        # Import timezone here to avoid circular import
        from django.utils import timezone
        # Check if token has expired
        return obj.expires_at < timezone.now()
    
    # Set the column name for is_expired method
    is_expired.boolean = True  # Display as boolean icon
    is_expired.short_description = 'Expired'  # Column header


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    """
    Admin interface for PasswordResetToken model
    Displays password reset tokens and their status
    """
    
    # Define columns to display in the list view
    list_display = [
        'user', 'token', 'used', 'created_at', 'expires_at',
        'is_expired'
    ]
    
    # Define filters for the sidebar
    list_filter = ['used', 'created_at', 'expires_at']
    
    # Define fields to search
    search_fields = ['user__username', 'user__email', 'token']
    
    # Define ordering
    ordering = ['-created_at']
    
    # Define read-only fields
    readonly_fields = ['user', 'token', 'created_at', 'expires_at']
    
    # Disable add permission (tokens are created programmatically)
    def has_add_permission(self, request):
        """
        Disable adding tokens through admin
        Tokens should only be created by the system
        """
        return False
    
    # Disable delete permission for used tokens (keep for audit trail)
    def has_delete_permission(self, request, obj=None):
        """
        Disable deleting used tokens
        Allow deleting unused/expired tokens only
        """
        if obj and obj.used:
            return False
        return True
    
    def is_expired(self, obj):
        """
        Custom method to display if token is expired
        Shows a boolean icon in the admin list
        """
        # Import timezone here to avoid circular import
        from django.utils import timezone
        # Check if token has expired
        return obj.expires_at < timezone.now()
    
    # Set the column name for is_expired method
    is_expired.boolean = True  # Display as boolean icon
    is_expired.short_description = 'Expired'  # Column header

