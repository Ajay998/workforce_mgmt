"""
Employee Models for Workforce Management System

This module defines the Employee model with comprehensive profile information,
employment details, and relationships to other system entities.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class Employee(models.Model):
    """
    Employee Model for managing employee profiles and information
    
    One-to-one relationship with User model, storing additional
    employment-specific information.
    """
    
    # Employment status choices
    class EmploymentStatus(models.TextChoices):
        """Employment status enumeration"""
        ACTIVE = 'ACTIVE', _('Active')           # Currently employed
        INACTIVE = 'INACTIVE', _('Inactive')     # Temporarily inactive
        TERMINATED = 'TERMINATED', _('Terminated')  # Employment ended
        RESIGNED = 'RESIGNED', _('Resigned')     # Employee resigned
    
    # One-to-one relationship with User model
    # Each User can have one Employee profile
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # Delete employee when user is deleted
        primary_key=True,  # Use user's id as employee's primary key
        related_name='employee_profile',
        help_text=_('User account associated with this employee.')
    )
    
    # Unique employee ID for company records (e.g., 'EMP001')
    employee_id = models.CharField(
        _('employee ID'),
        max_length=20,
        unique=True,
        db_index=True,
        help_text=_('Unique employee identifier.')
    )
    
    # Department assignment (foreign key to Department)
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,  # Keep employee record if department is deleted
        null=True,
        blank=True,
        related_name='employees',
        help_text=_('Department where employee works.')
    )
    
    # Job designation/title (e.g., 'Senior Software Engineer')
    designation = models.CharField(
        _('designation'),
        max_length=100,
        db_index=True,
        help_text=_('Job title or designation.')
    )
    
    # Date when employee joined the company
    joining_date = models.DateField(
        _('joining date'),
        db_index=True,
        help_text=_('Date when employee joined the organization.')
    )
    
    # Employment termination date (null if still employed)
    termination_date = models.DateField(
        _('termination date'),
        null=True,
        blank=True,
        help_text=_('Date when employment ended.')
    )
    
    # Employment status (active, inactive, terminated, resigned)
    employment_status = models.CharField(
        _('employment status'),
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
        db_index=True,
        help_text=_('Current employment status.')
    )
    
    # Salary information (monthly salary)
    salary = models.DecimalField(
        _('salary'),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],  # Must be positive
        help_text=_('Monthly salary amount.')
    )
    
    # Bank account details for salary transfer
    bank_account_number = models.CharField(
        _('bank account number'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('Bank account number for salary transfer.')
    )
    
    bank_name = models.CharField(
        _('bank name'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Name of the bank.')
    )
    
    bank_branch = models.CharField(
        _('bank branch'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Bank branch name.')
    )
    
    # Emergency contact information
    emergency_contact_name = models.CharField(
        _('emergency contact name'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Name of emergency contact person.')
    )
    
    emergency_contact_phone = models.CharField(
        _('emergency contact phone'),
        max_length=15,
        blank=True,
        null=True,
        help_text=_('Phone number of emergency contact.')
    )
    
    emergency_contact_relationship = models.CharField(
        _('emergency contact relationship'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('Relationship with emergency contact (e.g., Spouse, Parent).')
    )
    
    # Reporting manager (employee who this employee reports to)
    # Self-referential foreign key
    reporting_manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subordinates',
        help_text=_('Manager this employee reports to.')
    )
    
    # Address information
    address = models.TextField(
        _('address'),
        blank=True,
        null=True,
        help_text=_('Residential address.')
    )
    
    city = models.CharField(
        _('city'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('City of residence.')
    )
    
    state = models.CharField(
        _('state'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('State or province.')
    )
    
    country = models.CharField(
        _('country'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Country of residence.')
    )
    
    postal_code = models.CharField(
        _('postal code'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Postal or ZIP code.')
    )
    
    # Date of birth for age calculations
    date_of_birth = models.DateField(
        _('date of birth'),
        null=True,
        blank=True,
        help_text=_('Employee date of birth.')
    )
    
    # Gender information
    GENDER_CHOICES = [
        ('M', _('Male')),
        ('F', _('Female')),
        ('O', _('Other')),
        ('N', _('Prefer not to say')),
    ]
    
    gender = models.CharField(
        _('gender'),
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        null=True,
        help_text=_('Gender identity.')
    )
    
    # Additional notes about employee
    notes = models.TextField(
        _('notes'),
        blank=True,
        null=True,
        help_text=_('Additional notes or comments about employee.')
    )
    
    # Active status flag
    is_active = models.BooleanField(
        _('active'),
        default=True,
        db_index=True,
        help_text=_('Whether the employee is currently active.')
    )
    
    # Timestamp fields for audit trail
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Employee model"""
        db_table = 'employees'
        verbose_name = _('Employee')
        verbose_name_plural = _('Employees')
        ordering = ['-joining_date']  # Newest employees first
        indexes = [
            # Composite indexes for common queries
            models.Index(fields=['employment_status', 'is_active']),
            models.Index(fields=['department', 'employment_status']),
            models.Index(fields=['reporting_manager', 'is_active']),
        ]
    
    def __str__(self):
        """String representation of Employee"""
        return f"{self.employee_id} - {self.user.get_full_name()}"
    
    @property
    def full_name(self):
        """Get employee's full name from associated user"""
        return self.user.get_full_name()
    
    @property
    def years_of_service(self):
        """
        Calculate years of service
        
        Returns:
            int: Number of years employee has worked
        """
        from django.utils import timezone
        from dateutil.relativedelta import relativedelta
        
        # If terminated, calculate until termination date
        end_date = self.termination_date if self.termination_date else timezone.now().date()
        # Calculate difference in years
        delta = relativedelta(end_date, self.joining_date)
        return delta.years
    
    @property
    def age(self):
        """
        Calculate employee's age from date of birth
        
        Returns:
            int: Age in years, or None if date of birth not set
        """
        if not self.date_of_birth:
            return None
        
        from django.utils import timezone
        from dateutil.relativedelta import relativedelta
        
        # Calculate age
        delta = relativedelta(timezone.now().date(), self.date_of_birth)
        return delta.years
