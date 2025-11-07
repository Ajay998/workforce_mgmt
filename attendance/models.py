"""
Attendance Models for Workforce Management System

This module defines models for tracking employee attendance, clock-in/clock-out times,
and work hour calculations.

Author: Senior Backend Engineering Team
Date: November 2025
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class Attendance(models.Model):
    """
    Attendance Model for tracking employee daily attendance
    
    Records clock-in and clock-out times, calculates work hours,
    and tracks attendance status (present, absent, half-day, on-leave).
    """
    
    # Attendance status choices
    class AttendanceStatus(models.TextChoices):
        """Attendance status enumeration"""
        PRESENT = 'PRESENT', _('Present')        # Clocked in and out
        ABSENT = 'ABSENT', _('Absent')           # Did not clock in
        HALF_DAY = 'HALF_DAY', _('Half Day')    # Worked less than half shift
        ON_LEAVE = 'ON_LEAVE', _('On Leave')    # Approved leave
        LATE = 'LATE', _('Late')                 # Clocked in late
        EARLY_DEPARTURE = 'EARLY_DEPARTURE', _('Early Departure')  # Left early
    
    # Employee reference (foreign key)
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,  # Delete attendance records when employee is deleted
        related_name='attendance_records',
        db_index=True,
        help_text=_('Employee for this attendance record.')
    )
    
    # Attendance date
    date = models.DateField(
        _('attendance date'),
        db_index=True,
        default=timezone.now,
        help_text=_('Date of attendance.')
    )
    
    # Clock-in time (when employee starts work)
    clock_in = models.DateTimeField(
        _('clock in time'),
        null=True,
        blank=True,
        help_text=_('Time when employee clocked in.')
    )
    
    # Clock-out time (when employee ends work)
    clock_out = models.DateTimeField(
        _('clock out time'),
        null=True,
        blank=True,
        help_text=_('Time when employee clocked out.')
    )
    
    # Total work hours (calculated from clock-in and clock-out)
    work_hours = models.DecimalField(
        _('work hours'),
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text=_('Total hours worked.')
    )
    
    # Attendance status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.ABSENT,
        db_index=True,
        help_text=_('Attendance status for the day.')
    )
    
    # Notes or remarks about attendance
    notes = models.TextField(
        _('notes'),
        blank=True,
        null=True,
        help_text=_('Additional notes or remarks.')
    )
    
    # Late arrival flag
    is_late = models.BooleanField(
        _('late arrival'),
        default=False,
        help_text=_('Whether employee arrived late.')
    )
    
    # Early departure flag
    is_early_departure = models.BooleanField(
        _('early departure'),
        default=False,
        help_text=_('Whether employee left early.')
    )
    
    # Overtime hours (hours worked beyond normal shift)
    overtime_hours = models.DecimalField(
        _('overtime hours'),
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text=_('Overtime hours worked.')
    )
    
    # Timestamp fields for audit trail
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        """Meta options for Attendance model"""
        db_table = 'attendance'
        verbose_name = _('Attendance')
        verbose_name_plural = _('Attendance Records')
        ordering = ['-date', 'employee']
        # Unique constraint: one attendance record per employee per day
        unique_together = [['employee', 'date']]
        indexes = [
            models.Index(fields=['employee', 'date']),
            models.Index(fields=['status', 'date']),
            models.Index(fields=['-date']),
        ]
    
    def __str__(self):
        """String representation of Attendance"""
        return f"{self.employee.user.username} - {self.date} - {self.status}"
    
    def save(self, *args, **kwargs):
        """Override save to calculate work hours automatically"""
        # Calculate work hours if both clock-in and clock-out are present
        if self.clock_in and self.clock_out:
            # Calculate time difference
            duration = self.clock_out - self.clock_in
            # Convert to hours
            hours = duration.total_seconds() / 3600
            self.work_hours = round(hours, 2)
            
            # Update status based on work hours
            if hours >= 8:  # Full day threshold
                self.status = self.AttendanceStatus.PRESENT
            elif hours >= 4:  # Half day threshold
                self.status = self.AttendanceStatus.HALF_DAY
            
            # Calculate overtime (hours beyond 8-hour workday)
            if hours > 8:
                self.overtime_hours = round(hours - 8, 2)
        
        # Call parent save method
        super().save(*args, **kwargs)
    
    @property
    def formatted_work_hours(self):
        """
        Get formatted work hours as HH:MM
        
        Returns:
            str: Work hours formatted as "8h 30m"
        """
        if not self.work_hours:
            return "0h 0m"
        
        # Convert decimal hours to hours and minutes
        hours = int(self.work_hours)
        minutes = int((self.work_hours - hours) * 60)
        return f"{hours}h {minutes}m"
