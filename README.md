# Workforce Management System - Complete Implementation Guide

## 📋 Project Overview

A professional enterprise-grade Workforce Management System built with Django, Django REST Framework, PostgreSQL, Redis, Celery, and AWS S3.

**Author**: Senior Backend Engineering Team  
**Date**: November 2025  
**Tech Stack**: Django 4.2 + DRF + PostgreSQL + Redis + Celery + AWS S3 + Docker

---

## 🏗️ Architecture Overview

### System Components

1. **Backend Framework**: Django 4.2 + Django REST Framework
2. **Database**: PostgreSQL 15 (relational data storage)
3. **Cache & Queue**: Redis (caching + Celery broker)
4. **Task Queue**: Celery + Celery Beat (async tasks + scheduled jobs)
5. **Storage**: AWS S3 (file storage for payslips, documents)
6. **Authentication**: JWT (djangorestframework-simplejwt)
7. **Documentation**: Swagger/drf-yasg
8. **Deployment**: Docker + Docker Compose

### Project Modules

1. **accounts** - User authentication, JWT, role-based access
2. **employees** - Employee profile management
3. **departments** - Department and role hierarchies
4. **attendance** - Clock in/out, work hours tracking
5. **leaves** - Leave requests, approvals, balance tracking
6. **projects** - Project creation and management
7. **tasks** - Task assignment, tracking, comments, audit trail
8. **payroll** - Salary calculation, payslip generation
9. **notifications** - Email/in-app notifications
10. **reports** - Analytics, performance metrics, reports

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+
- AWS Account (for S3)
- SMTP credentials (for emails)

### Initial Setup

```bash
# 1. Clone or navigate to project directory
cd /home/flock/Documents/workforce_mgmt

# 2. Copy environment variables
cp .env.example .env

# 3. Edit .env file with your credentials
nano .env

# 4. Build Docker containers
docker-compose build

# 5. Start all services
docker-compose up -d

# 6. Check logs
docker-compose logs -f web

# 7. Access the application
# API: http://localhost:8000
# Admin: http://localhost:8000/admin
# Swagger Docs: http://localhost:8000/swagger/
# Flower (Celery Monitor): http://localhost:5555
```

### Local Development (without Docker)

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup PostgreSQL locally
# Create database 'workforce_db'

# 4. Update .env file
# Set DB_HOST=localhost

# 5. Run migrations
python manage.py migrate

# 6. Create superuser
python manage.py createsuperuser

# 7. Run development server
python manage.py runserver

# 8. In separate terminals, start Celery
celery -A workforce_mgmt worker --loglevel=info
celery -A workforce_mgmt beat --loglevel=info
```

---

## 📊 Database Schema

### Core Models

#### 1. User (accounts.User)
- Extended AbstractUser with role-based access
- Roles: ADMIN, MANAGER, EMPLOYEE
- Email verification and password reset support
- Profile picture support

#### 2. Employee (employees.Employee)
- One-to-one with User
- Employee ID, designation, joining date
- Salary information, emergency contacts
- Department association

#### 3. Department (departments.Department)
- Department hierarchy support
- Manager assignment
- Employee count tracking

#### 4. Attendance (attendance.Attendance)
- Clock in/out timestamps
- Work hours calculation
- Status: PRESENT, ABSENT, HALF_DAY, ON_LEAVE

#### 5. Leave (leaves.Leave)
- Leave types: CASUAL, SICK, PAID, UNPAID
- Approval workflow
- Leave balance tracking

#### 6. Project (projects.Project)
- Project details, timeline
- Manager and employee assignments
- Status tracking

#### 7. Task (tasks.Task)
- Task assignment to employees
- Priority, status, deadline
- Comments and audit trail

#### 8. Payroll (payroll.Payroll)
- Monthly salary calculation
- Deductions and bonuses
- Payslip PDF generation (S3)

#### 9. Notification (notifications.Notification)
- In-app and email notifications
- Read/unread status
- Notification types

---

## 🔐 Authentication & Authorization

### JWT Authentication Flow

1. **User Registration**
   - POST `/api/auth/register/`
   - Email verification link sent
   - Returns user data (without token)

2. **Email Verification**
   - GET `/api/auth/verify-email/<token>/`
   - Activates user account

3. **Login**
   - POST `/api/auth/login/`
   - Returns access & refresh tokens
   - Access token valid for 60 minutes
   - Refresh token valid for 7 days

4. **Token Refresh**
   - POST `/api/auth/token/refresh/`
   - Returns new access token

5. **Logout**
   - POST `/api/auth/logout/`
   - Blacklists refresh token

6. **Password Reset**
   - POST `/api/auth/password-reset/` - Request reset
   - POST `/api/auth/password-reset-confirm/` - Confirm reset

### Role-Based Permissions

```python
# Admin: Full access to all resources
# Manager: Department/team management, approval workflows
# Employee: Own data access, submit requests

# Example permission classes:
class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_admin

class IsManagerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_admin or request.user.is_manager

class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_admin or obj.user == request.user
```

---

## 🛠️ API Endpoints

### Authentication APIs

```
POST   /api/auth/register/              # User registration
POST   /api/auth/login/                 # User login
POST   /api/auth/logout/                # User logout
POST   /api/auth/token/refresh/         # Refresh access token
GET    /api/auth/verify-email/<token>/  # Verify email
POST   /api/auth/password-reset/        # Request password reset
POST   /api/auth/password-reset-confirm/ # Confirm password reset
GET    /api/auth/profile/               # Get user profile
PUT    /api/auth/profile/               # Update user profile
```

### Employee APIs

```
GET    /api/employees/                  # List all employees (paginated)
POST   /api/employees/                  # Create employee (Admin)
GET    /api/employees/<id>/             # Get employee details
PUT    /api/employees/<id>/             # Update employee
DELETE /api/employees/<id>/             # Delete employee (Admin)
GET    /api/employees/me/               # Get current user's employee profile
GET    /api/employees/search/           # Search employees by name/dept
```

### Department APIs

```
GET    /api/departments/                # List departments
POST   /api/departments/                # Create department (Admin)
GET    /api/departments/<id>/           # Get department details
PUT    /api/departments/<id>/           # Update department
DELETE /api/departments/<id>/           # Delete department
GET    /api/departments/<id>/employees/ # List department employees
```

### Attendance APIs

```
GET    /api/attendance/                 # List attendance records
POST   /api/attendance/clock-in/        # Clock in
POST   /api/attendance/clock-out/       # Clock out
GET    /api/attendance/my-attendance/   # Current user's attendance
GET    /api/attendance/summary/         # Attendance summary
GET    /api/attendance/report/          # Generate attendance report
```

### Leave APIs

```
GET    /api/leaves/                     # List leave requests
POST   /api/leaves/                     # Apply for leave
GET    /api/leaves/<id>/                # Get leave details
PUT    /api/leaves/<id>/                # Update leave request
DELETE /api/leaves/<id>/                # Cancel leave
POST   /api/leaves/<id>/approve/        # Approve leave (Manager)
POST   /api/leaves/<id>/reject/         # Reject leave (Manager)
GET    /api/leaves/balance/             # Get leave balance
GET    /api/leaves/pending-approvals/   # Pending leaves (Manager)
```

### Project APIs

```
GET    /api/projects/                   # List projects
POST   /api/projects/                   # Create project (Manager)
GET    /api/projects/<id>/              # Get project details
PUT    /api/projects/<id>/              # Update project
DELETE /api/projects/<id>/              # Delete project
POST   /api/projects/<id>/assign-employees/ # Assign employees
GET    /api/projects/<id>/tasks/        # Project tasks
GET    /api/projects/<id>/progress/     # Project progress report
```

### Task APIs

```
GET    /api/tasks/                      # List tasks
POST   /api/tasks/                      # Create task (Manager)
GET    /api/tasks/<id>/                 # Get task details
PUT    /api/tasks/<id>/                 # Update task
DELETE /api/tasks/<id>/                 # Delete task
POST   /api/tasks/<id>/comments/        # Add comment
GET    /api/tasks/<id>/history/         # Task audit trail
POST   /api/tasks/<id>/update-status/   # Update task status
GET    /api/tasks/my-tasks/             # Current user's tasks
```

### Payroll APIs

```
GET    /api/payroll/                    # List payroll records
POST   /api/payroll/generate/           # Generate payroll (Admin)
GET    /api/payroll/<id>/               # Get payroll details
GET    /api/payroll/<id>/download/      # Download payslip PDF
GET    /api/payroll/my-payslips/        # Current user's payslips
POST   /api/payroll/send-payslips/      # Email payslips to all
```

### Notification APIs

```
GET    /api/notifications/              # List notifications
GET    /api/notifications/<id>/         # Get notification details
POST   /api/notifications/<id>/read/    # Mark as read
POST   /api/notifications/mark-all-read/ # Mark all as read
DELETE /api/notifications/<id>/         # Delete notification
```

### Reports APIs

```
GET    /api/reports/attendance/         # Attendance report
GET    /api/reports/employee-performance/ # Performance metrics
GET    /api/reports/project-progress/   # Project progress
GET    /api/reports/leave-summary/      # Leave utilization
GET    /api/reports/dashboard/          # Admin dashboard stats
```

---

## ⚙️ Celery Background Tasks

### Scheduled Tasks (Celery Beat)

```python
# Daily at 23:59 - Mark absent employees
mark_absent_employees()

# Monthly on 1st at 00:00 - Generate payroll
generate_monthly_payroll()

# Daily at 09:00 - Send leave approval reminders
send_pending_leave_reminders()

# Daily at 10:00 - Send task deadline reminders
send_task_deadline_reminders()

# Weekly (Monday 08:00) - Attendance report
generate_weekly_attendance_report()

# Monthly on 1st at 06:00 - Performance report
generate_monthly_performance_report()

# Daily at 02:00 - Cleanup old notifications
cleanup_old_notifications()
```

### Async Tasks (On-Demand)

```python
# Send email notification
send_email_notification.delay(user_id, subject, message)

# Send leave approval email
send_leave_approval_email.delay(leave_id)

# Generate and upload payslip to S3
generate_payslip_pdf.delay(payroll_id)

# Send task assignment notification
notify_task_assignment.delay(task_id)

# Send project status update
send_project_update.delay(project_id)
```

---

## 📁 Project Structure

```
workforce_mgmt/
├── accounts/                    # Authentication & User management
│   ├── models.py               # User, PasswordResetToken, EmailVerificationToken
│   ├── serializers.py          # User serializers
│   ├── views.py                # Auth viewsets
│   ├── permissions.py          # Custom permissions
│   └── urls.py                 # Auth routes
├── employees/                   # Employee management
│   ├── models.py               # Employee model
│   ├── serializers.py          # Employee serializers
│   ├── views.py                # Employee viewsets
│   └── urls.py                 # Employee routes
├── departments/                 # Department management
│   ├── models.py               # Department model
│   ├── serializers.py          # Department serializers
│   ├── views.py                # Department viewsets
│   └── urls.py                 # Department routes
├── attendance/                  # Attendance tracking
│   ├── models.py               # Attendance model
│   ├── serializers.py          # Attendance serializers
│   ├── views.py                # Attendance viewsets
│   ├── tasks.py                # Celery tasks for attendance
│   └── urls.py                 # Attendance routes
├── leaves/                      # Leave management
│   ├── models.py               # Leave, LeaveBalance models
│   ├── serializers.py          # Leave serializers
│   ├── views.py                # Leave viewsets
│   ├── tasks.py                # Celery tasks for leave
│   └── urls.py                 # Leave routes
├── projects/                    # Project management
│   ├── models.py               # Project model
│   ├── serializers.py          # Project serializers
│   ├── views.py                # Project viewsets
│   └── urls.py                 # Project routes
├── tasks/                       # Task management
│   ├── models.py               # Task, TaskComment, TaskHistory models
│   ├── serializers.py          # Task serializers
│   ├── views.py                # Task viewsets
│   ├── tasks.py                # Celery tasks
│   └── urls.py                 # Task routes
├── payroll/                     # Payroll system
│   ├── models.py               # Payroll model
│   ├── serializers.py          # Payroll serializers
│   ├── views.py                # Payroll viewsets
│   ├── tasks.py                # Payroll generation tasks
│   ├── utils.py                # PDF generation utilities
│   └── urls.py                 # Payroll routes
├── notifications/               # Notification system
│   ├── models.py               # Notification model
│   ├── serializers.py          # Notification serializers
│   ├── views.py                # Notification viewsets
│   ├── tasks.py                # Notification sending tasks
│   └── urls.py                 # Notification routes
├── reports/                     # Reports & Analytics
│   ├── views.py                # Report viewsets
│   ├── tasks.py                # Report generation tasks
│   ├── utils.py                # Report utilities
│   └── urls.py                 # Report routes
├── workforce_mgmt/              # Project configuration
│   ├── __init__.py             # Celery app initialization
│   ├── settings.py             # Django settings
│   ├── celery.py               # Celery configuration
│   ├── urls.py                 # Main URL routing
│   └── wsgi.py                 # WSGI application
├── static/                      # Static files (CSS, JS, images)
├── media/                       # Media files (uploads)
├── templates/                   # HTML templates (emails)
├── logs/                        # Application logs
├── docker-compose.yml           # Docker services configuration
├── Dockerfile                   # Docker image definition
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables
├── .gitignore                   # Git ignore rules
└── README.md                    # Project documentation
```

---

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific app tests
pytest accounts/tests.py
pytest employees/tests.py

# Run specific test class
pytest accounts/tests.py::TestUserModel

# Run with verbose output
pytest -v

# Run in parallel
pytest -n auto
```

### Test Structure

```python
# Example test file: accounts/tests.py
from django.test import TestCase
from rest_framework.test import APITestCase
from accounts.models import User

class UserModelTest(TestCase):
    """Test User model"""
    
    def setUp(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_creation(self):
        """Test user is created correctly"""
        self.assertEqual(self.user.username, 'testuser')
        self.assertTrue(self.user.check_password('testpass123'))

class AuthAPITest(APITestCase):
    """Test authentication APIs"""
    
    def test_register(self):
        """Test user registration"""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123'
        }
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, 201)
```

---

## 📈 Performance Optimization

### Caching Strategy

```python
# Cache frequently accessed data
from django.core.cache import cache

# Cache employee list for 1 hour
employees = cache.get('all_employees')
if not employees:
    employees = Employee.objects.all()
    cache.set('all_employees', employees, 3600)

# Cache user permissions
user_perms = cache.get(f'user_perms_{user.id}')

# Invalidate cache on update
cache.delete('all_employees')
```

### Database Optimization

```python
# Use select_related for foreign keys
employees = Employee.objects.select_related('user', 'department')

# Use prefetch_related for many-to-many
projects = Project.objects.prefetch_related('employees', 'tasks')

# Use only() to fetch specific fields
employees = Employee.objects.only('user__username', 'employee_id')

# Use database indexes
class Meta:
    indexes = [
        models.Index(fields=['status', 'created_at']),
    ]

# Use queryset annotations for aggregations
from django.db.models import Count, Avg
stats = Employee.objects.aggregate(
    total=Count('id'),
    avg_salary=Avg('salary')
)
```

---

## 🔒 Security Best Practices

### Implemented Security Measures

1. **JWT Authentication**: Short-lived tokens with refresh mechanism
2. **Token Blacklisting**: Prevent reuse of logged-out tokens
3. **Password Hashing**: Django's PBKDF2 algorithm
4. **HTTPS Enforcement**: In production (via settings)
5. **CORS Configuration**: Whitelist allowed origins
6. **Rate Limiting**: API throttling (100/hour anon, 1000/hour auth)
7. **Input Validation**: DRF serializers with strict validation
8. **SQL Injection Prevention**: Django ORM parameterized queries
9. **XSS Protection**: Django templates auto-escape
10. **CSRF Protection**: Django middleware

### Additional Recommendations

```python
# 1. Use environment variables for secrets
SECRET_KEY = config('SECRET_KEY')

# 2. Implement request signing for critical operations
# 3. Add two-factor authentication (optional)
# 4. Log security events
# 5. Regular security audits with tools like:
#    - bandit (Python security linter)
#    - safety (dependency vulnerability checker)
```

---

## 🚀 Deployment

### Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Update `SECRET_KEY` with strong random value
- [ ] Configure proper `ALLOWED_HOSTS`
- [ ] Setup PostgreSQL with strong password
- [ ] Configure AWS S3 bucket and IAM user
- [ ] Setup SMTP for email sending
- [ ] Configure HTTPS/SSL certificates
- [ ] Setup Nginx reverse proxy
- [ ] Configure Docker container limits
- [ ] Setup monitoring (Sentry, New Relic)
- [ ] Configure backup strategy
- [ ] Setup CI/CD pipeline

### Docker Production Deployment

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  web:
    build: .
    command: gunicorn workforce_mgmt.wsgi:application --bind 0.0.0.0:8000 --workers 4
    environment:
      - DEBUG=False
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./staticfiles:/app/staticfiles
    depends_on:
      - web
```

---

## 📊 Monitoring & Logging

### Log Files

- **Application logs**: `logs/django.log`
- **Celery logs**: Via Docker logs or Flower
- **Database logs**: PostgreSQL logs
- **Redis logs**: Redis server logs

### Monitoring Tools

1. **Flower**: Celery task monitoring (http://localhost:5555)
2. **Django Admin**: Basic admin interface
3. **Database monitoring**: pg_stat_statements
4. **Application Performance Monitoring**: Sentry, New Relic

---

## 📚 Additional Resources

### Documentation Links

- Django: https://docs.djangoproject.com/
- DRF: https://www.django-rest-framework.org/
- Celery: https://docs.celeryproject.org/
- PostgreSQL: https://www.postgresql.org/docs/
- Redis: https://redis.io/documentation

### API Documentation

- **Swagger UI**: http://localhost:8000/swagger/
- **ReDoc**: http://localhost:8000/redoc/

---

## 👥 Team & Support

For questions, issues, or contributions:
- **Email**: team@workforcemgmt.com
- **Documentation**: This README
- **Issue Tracker**: GitHub Issues

---

**Built with ❤️ by Senior Backend Engineering Team**
