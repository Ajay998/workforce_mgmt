# Import Celery shared_task decorator to create tasks
from celery import shared_task
# Import Django's email sending utilities
from django.core.mail import send_mail
# Import Django settings to access email configuration
from django.conf import settings
# Import get_user_model to access the custom User model
from django.contrib.auth import get_user_model
# Import the token models for email verification and password reset
from .models import EmailVerificationToken, PasswordResetToken
# Import timezone utilities for datetime operations
from django.utils import timezone
# Import timedelta for calculating expiration times
from datetime import timedelta
# Import secrets for generating secure tokens
import secrets
# Import logging to log task execution
import logging

# Get the custom User model
User = get_user_model()
# Get logger instance for this module
logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_verification_email(self, user_id):
    """
    Celery task to send email verification link to new users
    Creates a verification token and sends email with verification link
    
    Args:
        user_id: ID of the user who needs email verification
    
    Returns:
        String message indicating success or failure
    """
    try:
        # Get the user object from database using user_id
        user = User.objects.get(id=user_id)
        
        # Check if user's email is already verified
        if user.is_email_verified:
            # Log that email is already verified
            logger.info(f"Email already verified for user: {user.username}")
            return f"Email already verified for user: {user.username}"
        
        # Delete any existing unused verification tokens for this user
        EmailVerificationToken.objects.filter(
            user=user,
            used=False
        ).delete()
        
        # Generate a secure random token (32 bytes = 64 hex characters)
        token = secrets.token_urlsafe(32)
        
        # Calculate expiration time (24 hours from now)
        expires_at = timezone.now() + timedelta(hours=24)
        
        # Create new email verification token in database
        verification_token = EmailVerificationToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )
        
        # Build the verification URL (use your frontend URL in production)
        # For local development, using localhost:8000
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
        
        # Prepare email subject
        subject = "Verify Your Email - Workforce Management System"
        
        # Prepare email message body
        message = f"""
        Hello {user.first_name},
        
        Thank you for registering with Workforce Management System!
        
        Please verify your email address by clicking the link below:
        {verification_url}
        
        This link will expire in 24 hours.
        
        If you didn't create an account, please ignore this email.
        
        Best regards,
        Workforce Management Team
        """
        
        # Send the email using Django's send_mail function
        send_mail(
            subject=subject,  # Email subject
            message=message,  # Email body (plain text)
            from_email=settings.DEFAULT_FROM_EMAIL,  # From email address
            recipient_list=[user.email],  # List of recipient emails
            fail_silently=False,  # Raise exception on failure
        )
        
        # Log successful email sending
        logger.info(f"Verification email sent to: {user.email}")
        
        # Return success message
        return f"Verification email sent to: {user.email}"
    
    except User.DoesNotExist:
        # Log error if user not found
        logger.error(f"User with id {user_id} does not exist")
        # Return error message
        return f"User with id {user_id} does not exist"
    
    except Exception as exc:
        # Log the exception
        logger.error(f"Error sending verification email: {str(exc)}")
        
        # Retry the task after 60 seconds (max 3 retries)
        raise self.retry(exc=exc, countdown=60)


@shared_task(bind=True, max_retries=3)
def send_password_reset_email(self, user_id):
    """
    Celery task to send password reset link to users
    Creates a reset token and sends email with reset link
    
    Args:
        user_id: ID of the user who requested password reset
    
    Returns:
        String message indicating success or failure
    """
    try:
        # Get the user object from database using user_id
        user = User.objects.get(id=user_id)
        
        # Delete any existing unused password reset tokens for this user
        PasswordResetToken.objects.filter(
            user=user,
            used=False
        ).delete()
        
        # Generate a secure random token (32 bytes = 64 hex characters)
        token = secrets.token_urlsafe(32)
        
        # Calculate expiration time (1 hour from now - security best practice)
        expires_at = timezone.now() + timedelta(hours=1)
        
        # Create new password reset token in database
        reset_token = PasswordResetToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )
        
        # Build the password reset URL (use your frontend URL in production)
        # For local development, using localhost:8000
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        
        # Prepare email subject
        subject = "Password Reset - Workforce Management System"
        
        # Prepare email message body
        message = f"""
        Hello {user.first_name},
        
        You have requested to reset your password for Workforce Management System.
        
        Please click the link below to reset your password:
        {reset_url}
        
        This link will expire in 1 hour for security reasons.
        
        If you didn't request a password reset, please ignore this email or contact support.
        
        Best regards,
        Workforce Management Team
        """
        
        # Send the email using Django's send_mail function
        send_mail(
            subject=subject,  # Email subject
            message=message,  # Email body (plain text)
            from_email=settings.DEFAULT_FROM_EMAIL,  # From email address
            recipient_list=[user.email],  # List of recipient emails
            fail_silently=False,  # Raise exception on failure
        )
        
        # Log successful email sending
        logger.info(f"Password reset email sent to: {user.email}")
        
        # Return success message
        return f"Password reset email sent to: {user.email}"
    
    except User.DoesNotExist:
        # Log error if user not found
        logger.error(f"User with id {user_id} does not exist")
        # Return error message
        return f"User with id {user_id} does not exist"
    
    except Exception as exc:
        # Log the exception
        logger.error(f"Error sending password reset email: {str(exc)}")
        
        # Retry the task after 60 seconds (max 3 retries)
        raise self.retry(exc=exc, countdown=60)


@shared_task
def send_welcome_email(user_id):
    """
    Celery task to send welcome email after successful email verification
    
    Args:
        user_id: ID of the user who just verified their email
    
    Returns:
        String message indicating success or failure
    """
    try:
        # Get the user object from database using user_id
        user = User.objects.get(id=user_id)
        
        # Prepare email subject
        subject = "Welcome to Workforce Management System!"
        
        # Prepare email message body
        message = f"""
        Hello {user.first_name},
        
        Welcome to Workforce Management System!
        
        Your email has been successfully verified and your account is now active.
        
        You can now log in and start using the system:
        {settings.FRONTEND_URL}/login
        
        If you have any questions, please contact our support team.
        
        Best regards,
        Workforce Management Team
        """
        
        # Send the email using Django's send_mail function
        send_mail(
            subject=subject,  # Email subject
            message=message,  # Email body (plain text)
            from_email=settings.DEFAULT_FROM_EMAIL,  # From email address
            recipient_list=[user.email],  # List of recipient emails
            fail_silently=False,  # Raise exception on failure
        )
        
        # Log successful email sending
        logger.info(f"Welcome email sent to: {user.email}")
        
        # Return success message
        return f"Welcome email sent to: {user.email}"
    
    except User.DoesNotExist:
        # Log error if user not found
        logger.error(f"User with id {user_id} does not exist")
        # Return error message
        return f"User with id {user_id} does not exist"
    
    except Exception as exc:
        # Log the exception
        logger.error(f"Error sending welcome email: {str(exc)}")
        # Return error message
        return f"Error sending welcome email: {str(exc)}"


@shared_task
def cleanup_expired_tokens():
    """
    Celery task to clean up expired verification and reset tokens
    Runs periodically to remove old unused tokens from database
    
    Returns:
        String message with count of deleted tokens
    """
    try:
        # Get current time
        now = timezone.now()
        
        # Delete expired email verification tokens
        deleted_verification = EmailVerificationToken.objects.filter(
            expires_at__lt=now,  # Tokens that expired before now
            used=False  # Only unused tokens
        ).delete()
        
        # Delete expired password reset tokens
        deleted_reset = PasswordResetToken.objects.filter(
            expires_at__lt=now,  # Tokens that expired before now
            used=False  # Only unused tokens
        ).delete()
        
        # Log the cleanup operation
        logger.info(
            f"Cleaned up {deleted_verification[0]} verification tokens "
            f"and {deleted_reset[0]} reset tokens"
        )
        
        # Return summary message
        return (
            f"Cleaned up {deleted_verification[0]} verification tokens "
            f"and {deleted_reset[0]} reset tokens"
        )
    
    except Exception as exc:
        # Log the exception
        logger.error(f"Error cleaning up expired tokens: {str(exc)}")
        # Return error message
        return f"Error cleaning up expired tokens: {str(exc)}"
