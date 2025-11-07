"""
Notification Models for Workforce Management System

This module defines models for in-app and email notifications.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Notification(models.Model):
    """
    Notification Model for managing system notifications
    
    Handles both in-app notifications and tracks email notifications
    sent to users for various events.
    """
    
    # Notification type choices
    class NotificationType(models.TextChoices):
        """Notification type enumeration"""
        INFO = 'INFO', _('Information')
        SUCCESS = 'SUCCESS', _('Success')
        WARNING = 'WARNING', _('Warning')
        ERROR = 'ERROR', _('Error')
        TASK_ASSIGNED = 'TASK_ASSIGNED', _('Task Assigned')
        TASK_UPDATED = 'TASK_UPDATED', _('Task Updated')
        LEAVE_APPROVED = 'LEAVE_APPROVED', _('Leave Approved')
        LEAVE_REJECTED = 'LEAVE_REJECTED', _('Leave Rejected')
        LEAVE_PENDING = 'LEAVE_PENDING', _('Leave Pending Approval')
        PAYROLL_GENERATED = 'PAYROLL_GENERATED', _('Payroll Generated')
        PROJECT_ASSIGNED = 'PROJECT_ASSIGNED', _('Project Assigned')
        ATTENDANCE_MARKED = 'ATTENDANCE_MARKED', _('Attendance Marked')
    
    # Recipient user
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # Delete notifications when user is deleted
        related_name='notifications',
        db_index=True,
        help_text=_('User who will receive this notification.')
    )
    
    # Notification type
    notification_type = models.CharField(
        _('type'),
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.INFO,
        db_index=True,
        help_text=_('Type of notification.')
    )
    
    # Notification title
    title = models.CharField(
        _('title'),
        max_length=200,
        help_text=_('Notification title.')
    )
    
    # Notification message
    message = models.TextField(
        _('message'),
        help_text=_('Notification message content.')
    )
    
    # Related object information (optional)
    # Generic foreign key fields for linking to any model
    related_object_type = models.CharField(
        _('related object type'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('Type of related object (e.g., Task, Leave, Payroll).')
    )
    
    related_object_id = models.IntegerField(
        _('related object ID'),
        blank=True,
        null=True,
        help_text=_('ID of related object.')
    )
    
    # URL to navigate when notification is clicked
    action_url = models.CharField(
        _('action URL'),
        max_length=500,
        blank=True,
        null=True,
        help_text=_('URL to navigate when notification is clicked.')
    )
    
    # Read status
    is_read = models.BooleanField(
        _('read'),
        default=False,
        db_index=True,
        help_text=_('Whether notification has been read.')
    )
    
    # Read timestamp
    read_at = models.DateTimeField(
        _('read at'),
        null=True,
        blank=True,
        help_text=_('When notification was read.')
    )
    
    # Email sent status
    email_sent = models.BooleanField(
        _('email sent'),
        default=False,
        help_text=_('Whether email notification was sent.')
    )
    
    # Email sent timestamp
    email_sent_at = models.DateTimeField(
        _('email sent at'),
        null=True,
        blank=True,
        help_text=_('When email was sent.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True, db_index=True)
    
    class Meta:
        """Meta options for Notification model"""
        db_table = 'notifications'
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']  # Newest notifications first
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['notification_type', '-created_at']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.user.username} - {self.title}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
    
    def mark_email_sent(self):
        """Mark email as sent"""
        from django.utils import timezone
        if not self.email_sent:
            self.email_sent = True
            self.email_sent_at = timezone.now()
            self.save()
