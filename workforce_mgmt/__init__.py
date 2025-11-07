"""
Workforce Management System Package Initialization

This module ensures that the Celery app is loaded when Django starts.
It imports the Celery app to make it available throughout the Django project.

Author: Senior Backend Engineering Team
Date: November 2025
"""

# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
# Import the Celery app instance from celery.py module
from .celery import app as celery_app

# Make the celery_app available at package level
# This allows importing celery_app directly from workforce_mgmt package
__all__ = ('celery_app',)
