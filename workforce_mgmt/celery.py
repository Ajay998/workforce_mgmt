"""
Celery Configuration for Workforce Management System

This module initializes and configures Celery for handling asynchronous tasks
such as email notifications, payroll generation, attendance tracking, and reports.

Author: Senior Backend Engineering Team
Date: November 2025
"""

import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
# This tells Celery where to find the Django project settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'workforce_mgmt.settings')

# Create a new Celery instance with the name matching the Django project
# The app name helps identify this Celery instance in monitoring tools
app = Celery('workforce_mgmt')

# Load configuration from Django settings
# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# namespace='CELERY' means all celery-related configuration keys
# should have a `CELERY_` prefix in Django settings.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django app configs.
# This automatically discovers tasks in each app's tasks.py file
app.autodiscover_tasks()


# ==============================================================================
# PERIODIC TASK SCHEDULE
# ==============================================================================

# Define scheduled tasks using Celery Beat
# These tasks run automatically at specified intervals
app.conf.beat_schedule = {
    # Daily task to mark absent employees at end of business day
    'mark-absent-employees-daily': {
        # Task name to execute
        'task': 'attendance.tasks.mark_absent_employees',
        # Schedule: Run every day at 11:59 PM
        'schedule': crontab(hour=23, minute=59),
        # Optional description for monitoring
        'options': {
            'description': 'Mark employees as absent if they did not clock in',
        }
    },
    
    # Monthly task to generate payroll for all employees
    'generate-monthly-payroll': {
        # Task name to execute
        'task': 'payroll.tasks.generate_monthly_payroll',
        # Schedule: Run on 1st day of month at 00:00 AM
        'schedule': crontab(day_of_month=1, hour=0, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Generate payroll for all employees at month end',
        }
    },
    
    # Daily task to send leave request reminders to managers
    'send-leave-approval-reminders': {
        # Task name to execute
        'task': 'leaves.tasks.send_pending_leave_reminders',
        # Schedule: Run every day at 9:00 AM
        'schedule': crontab(hour=9, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Remind managers about pending leave approvals',
        }
    },
    
    # Daily task to send task deadline reminders
    'send-task-deadline-reminders': {
        # Task name to execute
        'task': 'tasks.tasks.send_task_deadline_reminders',
        # Schedule: Run every day at 10:00 AM
        'schedule': crontab(hour=10, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Send reminders for tasks approaching deadline',
        }
    },
    
    # Weekly task to generate attendance reports
    'generate-weekly-attendance-report': {
        # Task name to execute
        'task': 'reports.tasks.generate_weekly_attendance_report',
        # Schedule: Run every Monday at 8:00 AM
        'schedule': crontab(day_of_week=1, hour=8, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Generate and email weekly attendance report to managers',
        }
    },
    
    # Monthly task to generate employee performance reports
    'generate-monthly-performance-report': {
        # Task name to execute
        'task': 'reports.tasks.generate_monthly_performance_report',
        # Schedule: Run on 1st day of month at 6:00 AM
        'schedule': crontab(day_of_month=1, hour=6, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Generate monthly employee performance reports',
        }
    },
    
    # Daily task to clean up old notifications
    'cleanup-old-notifications': {
        # Task name to execute
        'task': 'notifications.tasks.cleanup_old_notifications',
        # Schedule: Run every day at 2:00 AM
        'schedule': crontab(hour=2, minute=0),
        # Optional description for monitoring
        'options': {
            'description': 'Clean up notifications older than 30 days',
        }
    },
}


# ==============================================================================
# CELERY WORKER CONFIGURATION
# ==============================================================================

# Additional Celery configuration options
app.conf.update(
    # Enable UTC timezone for consistent task scheduling
    enable_utc=True,
    
    # Time limit for task execution (10 minutes)
    # Task will be killed if it exceeds this limit
    task_time_limit=600,
    
    # Soft time limit - sends exception to task after this time
    task_soft_time_limit=540,
    
    # Ignore results for certain task types to save memory
    task_ignore_result=False,
    
    # Store task results with extended info
    result_extended=True,
    
    # Worker pool type - prefork for better performance
    worker_pool='prefork',
    
    # Disable rate limiting (can be enabled per task if needed)
    worker_disable_rate_limits=True,
    
    # Task acknowledgement behavior
    # Late acknowledgement prevents task loss if worker crashes
    task_acks_late=True,
    
    # Reject on worker lost - requeue task if worker crashes
    task_reject_on_worker_lost=True,
    
    # Worker prefetch multiplier
    worker_prefetch_multiplier=4,
)


# Debug task to verify Celery is working
@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """
    Debug task to verify Celery is properly configured and running.
    This task can be called to test the Celery worker connection.
    
    Args:
        self: The task instance (automatically passed when bind=True)
    
    Returns:
        None (ignore_result=True means no result is stored)
    """
    print(f'Request: {self.request!r}')
