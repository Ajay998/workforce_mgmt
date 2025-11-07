"""
Payroll Management Models for Workforce Management System

This module defines models for payroll generation, salary calculations, and payslip management.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from decimal import Decimal


class Payroll(models.Model):
    """
    Payroll Model for managing monthly salary calculations and payslips
    
    Generates monthly payroll based on attendance, leaves, and salary structure.
    """
    
    # Payroll status choices
    class PayrollStatus(models.TextChoices):
        """Payroll status enumeration"""
        DRAFT = 'DRAFT', _('Draft')             # Being prepared
        PROCESSED = 'PROCESSED', _('Processed')  # Calculated and ready
        PAID = 'PAID', _('Paid')                 # Payment completed
        CANCELLED = 'CANCELLED', _('Cancelled')  # Cancelled
    
    # Employee reference
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,  # Delete payroll when employee is deleted
        related_name='payrolls',
        db_index=True,
        help_text=_('Employee for this payroll.')
    )
    
    # Payroll month (1-12)
    month = models.IntegerField(
        _('month'),
        db_index=True,
        validators=[MinValueValidator(1), MinValueValidator(12)],
        help_text=_('Payroll month (1-12).')
    )
    
    # Payroll year
    year = models.IntegerField(
        _('year'),
        db_index=True,
        help_text=_('Payroll year.')
    )
    
    # Basic salary (from employee record)
    basic_salary = models.DecimalField(
        _('basic salary'),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Base monthly salary.')
    )
    
    # Allowances (housing, transport, etc.)
    allowances = models.DecimalField(
        _('allowances'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Total allowances.')
    )
    
    # Bonuses (performance, project, etc.)
    bonuses = models.DecimalField(
        _('bonuses'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Total bonuses.')
    )
    
    # Overtime pay
    overtime_pay = models.DecimalField(
        _('overtime pay'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Overtime compensation.')
    )
    
    # Gross salary (basic + allowances + bonuses + overtime)
    gross_salary = models.DecimalField(
        _('gross salary'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text=_('Total gross salary before deductions.')
    )
    
    # Tax deductions
    tax_deduction = models.DecimalField(
        _('tax deduction'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Tax deductions.')
    )
    
    # Insurance deductions
    insurance_deduction = models.DecimalField(
        _('insurance deduction'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Insurance deductions.')
    )
    
    # Provident fund/pension deductions
    provident_fund_deduction = models.DecimalField(
        _('provident fund deduction'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Provident fund/pension deductions.')
    )
    
    # Leave deductions (unpaid leave)
    leave_deduction = models.DecimalField(
        _('leave deduction'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Deductions for unpaid leaves.')
    )
    
    # Other deductions
    other_deductions = models.DecimalField(
        _('other deductions'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text=_('Other miscellaneous deductions.')
    )
    
    # Total deductions
    total_deductions = models.DecimalField(
        _('total deductions'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text=_('Sum of all deductions.')
    )
    
    # Net salary (gross - deductions)
    net_salary = models.DecimalField(
        _('net salary'),
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text=_('Final salary amount after deductions.')
    )
    
    # Working days in month
    working_days = models.IntegerField(
        _('working days'),
        default=0,
        help_text=_('Total working days in the month.')
    )
    
    # Days present
    days_present = models.DecimalField(
        _('days present'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Days employee was present.')
    )
    
    # Days absent
    days_absent = models.DecimalField(
        _('days absent'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Days employee was absent.')
    )
    
    # Days on leave
    days_on_leave = models.DecimalField(
        _('days on leave'),
        max_digits=5,
        decimal_places=1,
        default=0.0,
        help_text=_('Days employee was on approved leave.')
    )
    
    # Overtime hours
    overtime_hours = models.DecimalField(
        _('overtime hours'),
        max_digits=6,
        decimal_places=2,
        default=0.00,
        help_text=_('Total overtime hours worked.')
    )
    
    # Payroll status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=PayrollStatus.choices,
        default=PayrollStatus.DRAFT,
        db_index=True,
        help_text=_('Payroll processing status.')
    )
    
    # Payment date
    payment_date = models.DateField(
        _('payment date'),
        null=True,
        blank=True,
        help_text=_('Date when payment was made.')
    )
    
    # Payslip PDF file (stored in S3)
    payslip_file = models.FileField(
        _('payslip file'),
        upload_to='payslips/',
        blank=True,
        null=True,
        help_text=_('Generated payslip PDF file.')
    )
    
    # Notes/remarks
    notes = models.TextField(
        _('notes'),
        blank=True,
        null=True,
        help_text=_('Additional notes or remarks.')
    )
    
    # Generated by (admin who generated payroll)
    generated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_payrolls',
        help_text=_('Admin who generated this payroll.')
    )
    
    # Timestamp fields
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Payroll model"""
        db_table = 'payrolls'
        verbose_name = _('Payroll')
        verbose_name_plural = _('Payrolls')
        # Unique constraint: one payroll per employee per month/year
        unique_together = [['employee', 'month', 'year']]
        ordering = ['-year', '-month', 'employee']
        indexes = [
            models.Index(fields=['employee', 'year', 'month']),
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['year', 'month']),
        ]
    
    def __str__(self):
        """String representation"""
        return f"{self.employee.user.username} - {self.month}/{self.year} - {self.net_salary}"
    
    def calculate_gross_salary(self):
        """Calculate gross salary from basic salary and additions"""
        self.gross_salary = (
            self.basic_salary + 
            self.allowances + 
            self.bonuses + 
            self.overtime_pay
        )
        return self.gross_salary
    
    def calculate_total_deductions(self):
        """Calculate total deductions"""
        self.total_deductions = (
            self.tax_deduction +
            self.insurance_deduction +
            self.provident_fund_deduction +
            self.leave_deduction +
            self.other_deductions
        )
        return self.total_deductions
    
    def calculate_net_salary(self):
        """Calculate net salary (gross - deductions)"""
        self.calculate_gross_salary()
        self.calculate_total_deductions()
        self.net_salary = self.gross_salary - self.total_deductions
        return self.net_salary
    
    def save(self, *args, **kwargs):
        """Override save to calculate salaries automatically"""
        # Calculate net salary before saving
        self.calculate_net_salary()
        # Call parent save method
        super().save(*args, **kwargs)
    
    @property
    def period_display(self):
        """Get formatted period display"""
        from datetime import date
        # Create date object and format month name
        period_date = date(self.year, self.month, 1)
        return period_date.strftime('%B %Y')
