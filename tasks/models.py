"""
Task Management Models for Workforce Management System

This module defines models for task assignment, tracking, comments, and audit trail.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Task(models.Model):
    """
    Task Model for managing work assignments
    
    Tracks task details, assignments, status, priority, and deadlines.
    """
    
    # Task status choices
    class TaskStatus(models.TextChoices):
        """Task status enumeration"""
        TODO = 'TODO', _('To Do')                # Not started
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')  # Work in progress
        IN_REVIEW = 'IN_REVIEW', _('In Review')      # Under review
        COMPLETED = 'COMPLETED', _('Completed')      # Finished
        ON_HOLD = 'ON_HOLD', _('On Hold')           # Temporarily paused
        CANCELLED = 'CANCELLED', _('Cancelled')      # Cancelled
    
    # Task priority choices
    class TaskPriority(models.TextChoices):
        """Task priority enumeration"""
        LOW = 'LOW', _('Low')
        MEDIUM = 'MEDIUM', _('Medium')
        HIGH = 'HIGH', _('High')
        URGENT = 'URGENT', _('Urgent')
    
    # Project reference (task belongs to a project)
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,  # Delete tasks when project is deleted
        related_name='tasks',
        db_index=True,
        help_text=_('Project this task belongs to.')
    )
    
    # Task title
    title = models.CharField(
        _('task title'),
        max_length=200,
        db_index=True,
        help_text=_('Title of the task.')
    )
    
    # Task description
    description = models.TextField(
        _('description'),
        help_text=_('Detailed task description.')
    )
    
    # Assigned employee
    assigned_to = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks',
        db_index=True,
        help_text=_('Employee assigned to this task.')
    )
    
    # Task creator (who created the task)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_tasks',
        help_text=_('User who created this task.')
    )
    
    # Task status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=TaskStatus.choices,
        default=TaskStatus.TODO,
        db_index=True,
        help_text=_('Current task status.')
    )
    
    # Task priority
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=TaskPriority.choices,
        default=TaskPriority.MEDIUM,
        db_index=True,
        help_text=_('Task priority level.')
    )
    
    # Estimated hours to complete
    estimated_hours = models.DecimalField(
        _('estimated hours'),
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Estimated hours to complete task.')
    )
    
    # Actual hours spent
    actual_hours = models.DecimalField(
        _('actual hours'),
        max_digits=6,
        decimal_places=2,
        default=0.00,
        help_text=_('Actual hours spent on task.')
    )
    
    # Start date
    start_date = models.DateField(
        _('start date'),
        null=True,
        blank=True,
        db_index=True,
        help_text=_('Task start date.')
    )
    
    # Due date/deadline
    due_date = models.DateField(
        _('due date'),
        null=True,
        blank=True,
        db_index=True,
        help_text=_('Task deadline.')
    )
    
    # Completion date
    completed_at = models.DateTimeField(
        _('completed at'),
        null=True,
        blank=True,
        help_text=_('When task was completed.')
    )
    
    # Task progress (0-100%)
    progress = models.IntegerField(
        _('progress'),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Task completion percentage.')
    )
    
    # Attachments (documents, files)
    attachment = models.FileField(
        _('attachment'),
        upload_to='task_attachments/',
        blank=True,
        null=True,
        help_text=_('Task attachment file.')
    )
    
    # Tags for categorization (comma-separated)
    tags = models.CharField(
        _('tags'),
        max_length=200,
        blank=True,
        null=True,
        help_text=_('Comma-separated tags for categorization.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Task model"""
        db_table = 'tasks'
        verbose_name = _('Task')
        verbose_name_plural = _('Tasks')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project', 'status']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['due_date']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.project.code} - {self.title}"
    
    def save(self, *args, **kwargs):
        """Override save to update completion timestamp"""
        from django.utils import timezone
        
        # Set completion timestamp when status changes to COMPLETED
        if self.status == self.TaskStatus.COMPLETED and not self.completed_at:
            self.completed_at = timezone.now()
            self.progress = 100
        
        # Call parent save method
        super().save(*args, **kwargs)
    
    @property
    def is_overdue(self):
        """Check if task is overdue"""
        from django.utils import timezone
        # Task is overdue if not completed and past due date
        return (self.status != self.TaskStatus.COMPLETED and 
                self.due_date and 
                self.due_date < timezone.now().date())
    
    @property
    def time_remaining(self):
        """Calculate days remaining until deadline"""
        from django.utils import timezone
        if not self.due_date:
            return None
        
        # Calculate difference
        delta = self.due_date - timezone.now().date()
        return delta.days


class TaskComment(models.Model):
    """
    TaskComment Model for adding comments and updates to tasks
    
    Enables team collaboration through comments on tasks.
    """
    
    # Task reference (comment belongs to a task)
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,  # Delete comments when task is deleted
        related_name='comments',
        db_index=True,
        help_text=_('Task this comment belongs to.')
    )
    
    # User who made the comment
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='task_comments',
        help_text=_('User who made this comment.')
    )
    
    # Comment text
    comment = models.TextField(
        _('comment'),
        help_text=_('Comment text.')
    )
    
    # Comment attachment (optional)
    attachment = models.FileField(
        _('attachment'),
        upload_to='task_comment_attachments/',
        blank=True,
        null=True,
        help_text=_('Optional attachment for comment.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for TaskComment model"""
        db_table = 'task_comments'
        verbose_name = _('Task Comment')
        verbose_name_plural = _('Task Comments')
        ordering = ['created_at']  # Chronological order
        indexes = [
            models.Index(fields=['task', 'created_at']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"Comment by {self.user.username} on {self.task.title}"


class TaskHistory(models.Model):
    """
    TaskHistory Model for audit trail of task changes
    
    Tracks all changes made to tasks for accountability and history.
    """
    
    # Task reference (history belongs to a task)
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,  # Delete history when task is deleted
        related_name='history',
        db_index=True,
        help_text=_('Task this history entry belongs to.')
    )
    
    # User who made the change
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='task_changes',
        help_text=_('User who made this change.')
    )
    
    # Field that was changed
    field_name = models.CharField(
        _('field name'),
        max_length=100,
        db_index=True,
        help_text=_('Name of the field that was changed.')
    )
    
    # Old value
    old_value = models.TextField(
        _('old value'),
        blank=True,
        null=True,
        help_text=_('Previous value of the field.')
    )
    
    # New value
    new_value = models.TextField(
        _('new value'),
        blank=True,
        null=True,
        help_text=_('New value of the field.')
    )
    
    # Change description
    change_description = models.TextField(
        _('change description'),
        blank=True,
        null=True,
        help_text=_('Description of what changed.')
    )
    
    # Timestamp when change occurred
    changed_at = models.DateTimeField(_('changed at'), auto_now_add=True)
    
    class Meta:
        """Meta options for TaskHistory model"""
        db_table = 'task_history'
        verbose_name = _('Task History')
        verbose_name_plural = _('Task Histories')
        ordering = ['-changed_at']  # Newest changes first
        indexes = [
            models.Index(fields=['task', '-changed_at']),
            models.Index(fields=['changed_by', '-changed_at']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.task.title} - {self.field_name} changed by {self.changed_by.username if self.changed_by else 'System'}"
