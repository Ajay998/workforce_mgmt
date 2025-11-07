"""from django.db import models

Custom User Model for Workforce Management System

# Create your models here.

This module defines a custom user model extending Django's AbstractUser.
It includes additional fields for role-based access control and user profile information.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User Model extending Django's AbstractUser
    
    This model adds role-based fields and profile information to the default User model.
    It supports different user types: Admin, Manager, and Employee.
    """
    
    # Define role choices for the user
    class Role(models.TextChoices):
        """User role enumeration for role-based access control"""
        ADMIN = 'ADMIN', _('Admin')          # Full system access
        MANAGER = 'MANAGER', _('Manager')    # Department/team management access
        EMPLOYEE = 'EMPLOYEE', _('Employee') # Basic employee access
    
    # Override email field to make it required and unique
    email = models.EmailField(
        _('email address'),
        unique=True,
        db_index=True,
        help_text=_('Required. User email address for login and communication.')
    )
    
    # User role field with choices
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE,
        db_index=True,
        help_text=_('User role determines access permissions in the system.')
    )
    
    # Phone number field for contact information
    phone_number = models.CharField(
        _('phone number'),
        max_length=15,
        blank=True,
        null=True,
        help_text=_('User contact phone number.')
    )
    
    # Email verification status
    is_email_verified = models.BooleanField(
        _('email verified'),
        default=False,
        help_text=_('Designates whether the user has verified their email address.')
    )
    
    # Profile picture field for user avatar
    profile_picture = models.ImageField(
        _('profile picture'),
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        help_text=_('User profile picture/avatar.')
    )
    
    # Timestamp fields for tracking
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # Define which field is used for authentication
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']
    
    class Meta:
        """Meta options for User model"""
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['email', 'is_email_verified']),
        ]
    
    def __str__(self):
        """String representation of the User model"""
        return self.get_full_name() or self.username
    
    def get_full_name(self):
        """Return the user's full name"""
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.username
    
    @property
    def is_admin(self):
        """Check if user has admin role"""
        return self.role == self.Role.ADMIN
    
    @property
    def is_manager(self):
        """Check if user has manager role"""
        return self.role == self.Role.MANAGER
    
    @property
    def is_employee(self):
        """Check if user has employee role"""
        return self.role == self.Role.EMPLOYEE


class PasswordResetToken(models.Model):
    """Model to store password reset tokens for secure password recovery"""
    
    # User who requested password reset
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_reset_tokens',
        help_text=_('User who requested password reset.')
    )
    
    # Unique token string for verification
    token = models.CharField(
        _('token'),
        max_length=255,
        unique=True,
        db_index=True,
        help_text=_('Unique token for password reset verification.')
    )
    
    # Token timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    expires_at = models.DateTimeField(_('expires at'), help_text=_('When the token expires.'))
    used = models.BooleanField(_('used'), default=False, help_text=_('Whether the token has been used.'))
    
    class Meta:
        """Meta options for PasswordResetToken model"""
        db_table = 'password_reset_tokens'
        verbose_name = _('Password Reset Token')
        verbose_name_plural = _('Password Reset Tokens')
        ordering = ['-created_at']
        indexes = [models.Index(fields=['token', 'used', 'expires_at'])]
    
    def __str__(self):
        """String representation"""
        return f"Password reset token for {self.user.username}"
    
    @property
    def is_valid(self):
        """Check if token is still valid"""
        from django.utils import timezone
        return not self.used and self.expires_at > timezone.now()


class EmailVerificationToken(models.Model):
    """Model to store email verification tokens"""
    
    # User who needs email verification
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='email_verification_tokens',
        help_text=_('User who needs email verification.')
    )
    
    # Unique token for email verification
    token = models.CharField(
        _('token'),
        max_length=255,
        unique=True,
        db_index=True,
        help_text=_('Unique token for email verification.')
    )
    
    # Token timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    expires_at = models.DateTimeField(_('expires at'))
    verified = models.BooleanField(_('verified'), default=False)
    
    class Meta:
        """Meta options for EmailVerificationToken model"""
        db_table = 'email_verification_tokens'
        verbose_name = _('Email Verification Token')
        verbose_name_plural = _('Email Verification Tokens')
        ordering = ['-created_at']
        indexes = [models.Index(fields=['token', 'verified', 'expires_at'])]
    
    def __str__(self):
        """String representation"""
        return f"Email verification token for {self.user.username}"
    
    @property
    def is_valid(self):
        """Check if token is still valid"""
        from django.utils import timezone
        return not self.verified and self.expires_at > timezone.now()
