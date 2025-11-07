"""
Leave Management Models for Workforce Management System

This module defines models for leave requests, approvals, and leave balance tracking.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class LeaveType(models.Model):
    """
    LeaveType Model defining different types of leaves available
    
    Examples: Casual Leave, Sick Leave, Paid Leave, Unpaid Leave, etc.
    """
    
    # Name of leave type
    name = models.CharField(
        _('leave type name'),
        max_length=50,
        unique=True,
        db_index=True,
        help_text=_('Name of the leave type.')
    )
    
    # Short code for leave type (e.g., 'CL', 'SL', 'PL')
    code = models.CharField(
        _('code'),
        max_length=10,
        unique=True,
        help_text=_('Short code for leave type.')
    )
    
    # Description of leave type
    description = models.TextField(
        _('description'),
        blank=True,
        null=True,
        help_text=_('Description of leave type.')
    )
    
    # Annual quota (days per year)
    annual_quota = models.DecimalField(
        _('annual quota'),
        max_digits=5,
        decimal_places=1,
        validators=[MinValueValidator(Decimal('0.0'))],
        help_text=_('Number of days available per year.')
    )
    
    # Whether leave is paid
    is_paid = models.BooleanField(
        _('paid leave'),
        default=True,
        help_text=_('Whether this leave type is paid.')
    )
    
    # Whether leave requires approval
    requires_approval = models.BooleanField(
        _('requires approval'),
        default=True,
        help_text=_('Whether this leave type requires manager approval.')
    )
    
    # Active status
    is_active = models.BooleanField(
        _('active'),
        default=True,
        db_index=True,
        help_text=_('Whether this leave type is currently active.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for LeaveType model"""
        db_table = 'leave_types'
        verbose_name = _('Leave Type')
        verbose_name_plural = _('Leave Types')
        ordering = ['name']
    
    def __str__(self):
        """String representation"""
        return f"{self.code} - {self.name}"


class Leave(models.Model):
    """
    Leave Model for managing leave requests and approvals
    
    Tracks leave applications, approval workflow, and leave days consumed.
    """
    
    # Leave status choices
    class LeaveStatus(models.TextChoices):
        """Leave request status enumeration"""
        PENDING = 'PENDING', _('Pending')        # Awaiting approval
        APPROVED = 'APPROVED', _('Approved')     # Approved by manager
        REJECTED = 'REJECTED', _('Rejected')     # Rejected by manager
        CANCELLED = 'CANCELLED', _('Cancelled')  # Cancelled by employee
    
    # Employee who is requesting leave
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,  # Delete leave records when employee is deleted
        related_name='leave_requests',
        db_index=True,
        help_text=_('Employee requesting leave.')
    )
    
    # Type of leave being requested
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,  # Prevent deletion of leave type if leaves exist
        related_name='leaves',
        db_index=True,
        help_text=_('Type of leave being requested.')
    )
    
    # Leave start date
    start_date = models.DateField(
        _('start date'),
        db_index=True,
        help_text=_('Leave start date.')
    )
    
    # Leave end date
    end_date = models.DateField(
        _('end date'),
        db_index=True,
        help_text=_('Leave end date.')
    )
    
    # Number of days (calculated from start and end dates)
    days = models.DecimalField(
        _('number of days'),
        max_digits=5,
        decimal_places=1,
        validators=[MinValueValidator(Decimal('0.5'))],  # Minimum half-day
        help_text=_('Number of leave days.')
    )
    
    # Reason for leave
    reason = models.TextField(
        _('reason'),
        help_text=_('Reason for leave request.')
    )
    
    # Leave status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING,
        db_index=True,
        help_text=_('Current status of leave request.')
    )
    
    # Approver (manager who approves/rejects)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves',
        help_text=_('Manager who approved/rejected the leave.')
    )
    
    # Approval date
    approved_at = models.DateTimeField(
        _('approved at'),
        null=True,
        blank=True,
        help_text=_('When leave was approved/rejected.')
    )
    
    # Approval/rejection comments
    approval_comments = models.TextField(
        _('approval comments'),
        blank=True,
        null=True,
        help_text=_('Comments from approver.')
    )
    
    # Attachment (medical certificate, etc.)
    attachment = models.FileField(
        _('attachment'),
        upload_to='leave_attachments/',
        blank=True,
        null=True,
        help_text=_('Supporting document for leave request.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Leave model"""
        db_table = 'leaves'
        verbose_name = _('Leave')
        verbose_name_plural = _('Leaves')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['employee', 'status']),
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['start_date', 'end_date']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.employee.user.username} - {self.leave_type.name} - {self.start_date} to {self.end_date}"
    
    def save(self, *args, **kwargs):
        """Override save to calculate leave days automatically"""
        # Calculate days if not provided
        if self.start_date and self.end_date and not self.days:
            # Calculate number of days (inclusive)
            delta = self.end_date - self.start_date
            self.days = delta.days + 1
        
        # Call parent save method
        super().save(*args, **kwargs)
    
    @property
    def is_pending(self):
        """Check if leave is pending approval"""
        return self.status == self.LeaveStatus.PENDING
    
    @property
    def is_approved(self):
        """Check if leave is approved"""
        return self.status == self.LeaveStatus.APPROVED


class LeaveBalance(models.Model):
    """
    LeaveBalance Model for tracking employee leave balances
    
    Maintains leave quota and consumed leaves for each employee and leave type.
    """
    
    # Employee reference
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_balances',
        db_index=True,
        help_text=_('Employee for leave balance.')
    )
    
    # Leave type reference
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.CASCADE,
        related_name='balances',
        db_index=True,
        help_text=_('Type of leave.')
    )
    
    # Year for which balance is tracked
    year = models.IntegerField(
        _('year'),
        db_index=True,
        help_text=_('Year for leave balance.')
    )
    
    # Total allocated leaves for the year
    total_allocated = models.DecimalField(
        _('total allocated'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Total leaves allocated for the year.')
    )
    
    # Leaves consumed
    consumed = models.DecimalField(
        _('consumed'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Leaves consumed.')
    )
    
    # Remaining balance (calculated)
    remaining = models.DecimalField(
        _('remaining'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Remaining leave balance.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for LeaveBalance model"""
        db_table = 'leave_balances'
        verbose_name = _('Leave Balance')
        verbose_name_plural = _('Leave Balances')
        # Unique constraint: one balance record per employee, leave type, and year
        unique_together = [['employee', 'leave_type', 'year']]
        ordering = ['-year', 'employee']
        indexes = [
            models.Index(fields=['employee', 'year']),
            models.Index(fields=['year', 'leave_type']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.employee.user.username} - {self.leave_type.name} - {self.year} - {self.remaining} days left"
    
    def save(self, *args, **kwargs):
        """Override save to calculate remaining balance"""
        # Calculate remaining balance
        self.remaining = self.total_allocated - self.consumed
        # Call parent save method
        super().save(*args, **kwargs)
    
    def update_balance(self):
        """Recalculate consumed and remaining leaves"""
        # Get approved leaves for this employee, leave type, and year
        approved_leaves = Leave.objects.filter(
            employee=self.employee,
            leave_type=self.leave_type,
            status=Leave.LeaveStatus.APPROVED,
            start_date__year=self.year
        )
        
        # Sum total consumed days
        from django.db.models import Sum
        total_consumed = approved_leaves.aggregate(Sum('days'))['days__sum'] or 0
        
        # Update consumed and save
        self.consumed = total_consumed
        self.save()
