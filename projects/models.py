"""
Project Management Models for Workforce Management System

This module defines models for project creation, management, and employee assignment.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Project(models.Model):
    """
    Project Model for managing organizational projects
    
    Tracks project details, timeline, status, and employee assignments.
    """
    
    # Project status choices
    class ProjectStatus(models.TextChoices):
        """Project status enumeration"""
        PLANNING = 'PLANNING', _('Planning')         # Initial planning phase
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')  # Active development
        ON_HOLD = 'ON_HOLD', _('On Hold')           # Temporarily paused
        COMPLETED = 'COMPLETED', _('Completed')     # Successfully finished
        CANCELLED = 'CANCELLED', _('Cancelled')     # Project cancelled
    
    # Project priority choices
    class ProjectPriority(models.TextChoices):
        """Project priority enumeration"""
        LOW = 'LOW', _('Low')
        MEDIUM = 'MEDIUM', _('Medium')
        HIGH = 'HIGH', _('High')
        CRITICAL = 'CRITICAL', _('Critical')
    
    # Project name
    name = models.CharField(
        _('project name'),
        max_length=200,
        db_index=True,
        help_text=_('Name of the project.')
    )
    
    # Project code/identifier
    code = models.CharField(
        _('project code'),
        max_length=20,
        unique=True,
        db_index=True,
        help_text=_('Unique project code.')
    )
    
    # Project description
    description = models.TextField(
        _('description'),
        help_text=_('Detailed project description.')
    )
    
    # Project manager (must be MANAGER or ADMIN)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_projects',
        limit_choices_to={'role__in': ['MANAGER', 'ADMIN']},
        help_text=_('Project manager.')
    )
    
    # Department owning the project
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        help_text=_('Department responsible for project.')
    )
    
    # Assigned employees (many-to-many relationship)
    employees = models.ManyToManyField(
        'employees.Employee',
        related_name='assigned_projects',
        blank=True,
        help_text=_('Employees assigned to this project.')
    )
    
    # Client name (if external project)
    client_name = models.CharField(
        _('client name'),
        max_length=200,
        blank=True,
        null=True,
        help_text=_('Client or customer name.')
    )
    
    # Project start date
    start_date = models.DateField(
        _('start date'),
        db_index=True,
        help_text=_('Project start date.')
    )
    
    # Project end date (planned)
    end_date = models.DateField(
        _('end date'),
        db_index=True,
        help_text=_('Planned project end date.')
    )
    
    # Actual completion date
    actual_end_date = models.DateField(
        _('actual end date'),
        null=True,
        blank=True,
        help_text=_('Actual project completion date.')
    )
    
    # Project status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.PLANNING,
        db_index=True,
        help_text=_('Current project status.')
    )
    
    # Project priority
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=ProjectPriority.choices,
        default=ProjectPriority.MEDIUM,
        db_index=True,
        help_text=_('Project priority level.')
    )
    
    # Budget information
    budget = models.DecimalField(
        _('budget'),
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Project budget amount.')
    )
    
    # Progress percentage (0-100)
    progress_percentage = models.IntegerField(
        _('progress percentage'),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Project completion percentage (0-100).')
    )
    
    # Project notes
    notes = models.TextField(
        _('notes'),
        blank=True,
        null=True,
        help_text=_('Additional project notes.')
    )
    
    # Active status
    is_active = models.BooleanField(
        _('active'),
        default=True,
        db_index=True,
        help_text=_('Whether project is active.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Project model"""
        db_table = 'projects'
        verbose_name = _('Project')
        verbose_name_plural = _('Projects')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['manager', 'status']),
            models.Index(fields=['start_date', 'end_date']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.code} - {self.name}"
    
    @property
    def is_overdue(self):
        """Check if project is overdue"""
        from django.utils import timezone
        # Project is overdue if not completed and past end date
        return (self.status != self.ProjectStatus.COMPLETED and 
                self.end_date < timezone.now().date())
    
    @property
    def employee_count(self):
        """Get number of assigned employees"""
        return self.employees.count()
    
    @property
    def task_count(self):
        """Get number of tasks in project"""
        return self.tasks.count()
    
    @property
    def completed_task_count(self):
        """Get number of completed tasks"""
        return self.tasks.filter(status='COMPLETED').count()
    
    def calculate_progress(self):
        """Calculate project progress based on completed tasks"""
        total_tasks = self.task_count
        if total_tasks == 0:
            return 0
        
        completed_tasks = self.completed_task_count
        progress = (completed_tasks / total_tasks) * 100
        return round(progress, 2)
    
    def update_progress(self):
        """Update progress percentage based on task completion"""
        self.progress_percentage = int(self.calculate_progress())
        self.save()
