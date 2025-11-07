"""
Department Models for Workforce Management System

This module defines the Department model for organizing employees
into hierarchical organizational units.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Department(models.Model):
    """
    Department Model for organizational structure
    
    Represents a department within the organization with manager assignment
    and hierarchical structure support (parent-child departments).
    """
    
    # Department name (required, unique)
    name = models.CharField(
        _('department name'),
        max_length=100,
        unique=True,
        db_index=True,
        help_text=_('Name of the department.')
    )
    
    # Department code for quick reference (e.g., 'IT', 'HR', 'FIN')
    code = models.CharField(
        _('department code'),
        max_length=10,
        unique=True,
        db_index=True,
        help_text=_('Short code for the department.')
    )
    
    # Description of department's purpose and responsibilities
    description = models.TextField(
        _('description'),
        blank=True,
        null=True,
        help_text=_('Description of the department.')
    )
    
    # Department manager (foreign key to User with MANAGER or ADMIN role)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # Keep department if manager is deleted
        null=True,
        blank=True,
        related_name='managed_departments',
        limit_choices_to={'role__in': ['MANAGER', 'ADMIN']},  # Only managers/admins
        help_text=_('Manager responsible for this department.')
    )
    
    # Parent department for hierarchical structure (optional)
    # Allows creating nested department structures like IT -> IT-Support
    parent_department = models.ForeignKey(
        'self',  # Self-referential foreign key
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sub_departments',
        help_text=_('Parent department for hierarchical organization.')
    )
    
    # Department status (active/inactive)
    is_active = models.BooleanField(
        _('active'),
        default=True,
        db_index=True,
        help_text=_('Whether the department is currently active.')
    )
    
    # Timestamp fields for audit trail
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Department model"""
        db_table = 'departments'
        verbose_name = _('Department')
        verbose_name_plural = _('Departments')
        ordering = ['name']  # Alphabetical ordering
        indexes = [
            # Composite index for common queries
            models.Index(fields=['is_active', 'created_at']),
            models.Index(fields=['manager', 'is_active']),
        ]
    
    def __str__(self):
        """String representation of Department"""
        return f"{self.code} - {self.name}"
    
    @property
    def employee_count(self):
        """
        Get total number of employees in this department
        
        Returns:
            int: Number of employees in the department
        """
        return self.employees.filter(is_active=True).count()
    
    @property
    def full_path(self):
        """
        Get full hierarchical path of department
        
        Returns:
            str: Full path like "Parent > Child > Current"
        """
        if self.parent_department:
            return f"{self.parent_department.full_path} > {self.name}"
        return self.name
