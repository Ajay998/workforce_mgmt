# Workforce Management System - Project Structure

## 📁 Complete Directory Structure

```
workforce_mgmt/
│
├── 📄 manage.py                          # Django management script
├── 📄 requirements.txt                   # Python dependencies
├── 📄 Dockerfile                         # Docker container definition
├── 📄 docker-compose.yml                 # Multi-container Docker configuration
├── 📄 entrypoint.sh                      # Docker entrypoint script
├── 📄 .env                               # Environment variables (sensitive)
├── 📄 .env.example                       # Environment template
├── 📄 .gitignore                         # Git ignore rules
├── 📄 README.md                          # Project documentation
├── 📄 IMPLEMENTATION_GUIDE.md            # Step-by-step implementation
├── 📄 API_DOCUMENTATION.md               # Complete API reference
│
├── 📁 workforce_mgmt/                    # Main Django project directory
│   ├── 📄 __init__.py                   # Package initialization + Celery import
│   ├── 📄 settings.py                   # Django settings (900+ lines, fully commented)
│   ├── 📄 celery.py                     # Celery configuration + Beat schedule
│   ├── 📄 urls.py                       # Main URL routing (to be created)
│   ├── 📄 wsgi.py                       # WSGI application entry point
│   └── 📄 asgi.py                       # ASGI application entry point
│
├── 📁 accounts/                          # User authentication & management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py                       # App configuration
│   ├── 📄 models.py                     # ✅ User, PasswordResetToken, EmailVerificationToken
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 permissions.py                # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/                   # Database migrations
│
├── 📁 employees/                         # Employee management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Employee model with full profile
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 departments/                       # Department management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Department model with hierarchy
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 attendance/                        # Attendance tracking
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Attendance model with clock-in/out
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 leaves/                            # Leave management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ LeaveType, Leave, LeaveBalance
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 projects/                          # Project management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Project model
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 tasks/                             # Task management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Task, TaskComment, TaskHistory
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 payroll/                           # Payroll management
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Payroll model
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 utils.py                      # To be created (PDF generation)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 notifications/                     # Notification system
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ Notification model
│   ├── 📄 serializers.py                # To be created
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 reports/                           # Reports & analytics
│   ├── 📄 __init__.py
│   ├── 📄 apps.py
│   ├── 📄 models.py                     # ✅ ReportTemplate, GeneratedReport
│   ├── 📄 views.py                      # To be created
│   ├── 📄 urls.py                       # To be created
│   ├── 📄 tasks.py                      # To be created (Celery tasks)
│   ├── 📄 utils.py                      # To be created (Report utilities)
│   ├── 📄 admin.py                      # To be created
│   ├── 📄 tests.py                      # To be created
│   └── 📁 migrations/
│
├── 📁 static/                            # Static files (CSS, JS, images)
│   ├── 📁 css/
│   ├── 📁 js/
│   └── 📁 images/
│
├── 📁 media/                             # User-uploaded files
│   ├── 📁 profile_pictures/
│   ├── 📁 leave_attachments/
│   ├── 📁 task_attachments/
│   ├── 📁 payslips/
│   └── 📁 reports/
│
├── 📁 staticfiles/                       # Collected static files (production)
│
├── 📁 templates/                         # HTML templates
│   ├── 📁 emails/                       # Email templates
│   │   ├── 📄 welcome.html
│   │   ├── 📄 leave_approval.html
│   │   ├── 📄 task_assigned.html
│   │   └── 📄 payslip.html
│   └── 📁 admin/                        # Custom admin templates
│
├── 📁 logs/                              # Application logs
│   └── 📄 django.log
│
└── 📁 venv/                              # Python virtual environment (local dev)
```

---

## 📊 Model Relationships

### Entity Relationship Overview

```
User (1) ←→ (1) Employee
    ↓
    (Manager) ←→ Department ←→ Employee (Many)
    ↓
    Project ←→ Task
    ↓
    Employee ←→ Attendance
    Employee ←→ Leave
    Employee ←→ Payroll
    User ←→ Notification
```

### Detailed Model Dependencies

#### accounts.User
- **Extended from:** AbstractUser
- **Related to:**
  - Employee (one-to-one)
  - PasswordResetToken (one-to-many)
  - EmailVerificationToken (one-to-many)
  - Project.manager (foreign key)
  - Task.created_by (foreign key)
  - TaskComment.user (foreign key)
  - TaskHistory.changed_by (foreign key)
  - Notification.user (foreign key)

#### employees.Employee
- **Extends:** User (one-to-one)
- **Related to:**
  - Department (foreign key)
  - Employee.reporting_manager (self-referential)
  - Attendance (one-to-many)
  - Leave (one-to-many)
  - LeaveBalance (one-to-many)
  - Project.employees (many-to-many)
  - Task.assigned_to (foreign key)
  - Payroll (one-to-many)

#### departments.Department
- **Related to:**
  - User.manager (foreign key)
  - Department.parent_department (self-referential)
  - Employee (one-to-many)
  - Project (one-to-many)

#### attendance.Attendance
- **Related to:**
  - Employee (foreign key)
- **Unique Constraint:** employee + date

#### leaves.LeaveType
- **Related to:**
  - Leave (one-to-many)
  - LeaveBalance (one-to-many)

#### leaves.Leave
- **Related to:**
  - Employee (foreign key)
  - LeaveType (foreign key)
  - User.approved_by (foreign key)

#### leaves.LeaveBalance
- **Related to:**
  - Employee (foreign key)
  - LeaveType (foreign key)
- **Unique Constraint:** employee + leave_type + year

#### projects.Project
- **Related to:**
  - User.manager (foreign key)
  - Department (foreign key)
  - Employee (many-to-many)
  - Task (one-to-many)

#### tasks.Task
- **Related to:**
  - Project (foreign key)
  - Employee.assigned_to (foreign key)
  - User.created_by (foreign key)
  - TaskComment (one-to-many)
  - TaskHistory (one-to-many)

#### tasks.TaskComment
- **Related to:**
  - Task (foreign key)
  - User (foreign key)

#### tasks.TaskHistory
- **Related to:**
  - Task (foreign key)
  - User.changed_by (foreign key)

#### payroll.Payroll
- **Related to:**
  - Employee (foreign key)
  - User.generated_by (foreign key)
- **Unique Constraint:** employee + month + year

#### notifications.Notification
- **Related to:**
  - User (foreign key)
  - Generic relation to any model

#### reports.ReportTemplate
- **Related to:**
  - User.created_by (foreign key)
  - GeneratedReport (one-to-many)

#### reports.GeneratedReport
- **Related to:**
  - ReportTemplate (foreign key)
  - User.generated_by (foreign key)

---

## 🔑 Key Features by Module

### 1. accounts (Authentication & Authorization)
- **Features:**
  - Custom User model with roles (Admin, Manager, Employee)
  - JWT authentication (access + refresh tokens)
  - Email verification
  - Password reset with tokens
  - Profile management
  - Role-based permissions

### 2. employees (Employee Management)
- **Features:**
  - Complete employee profile
  - Department assignment
  - Salary information
  - Bank details
  - Emergency contacts
  - Employment status tracking
  - Reporting hierarchy

### 3. departments (Organizational Structure)
- **Features:**
  - Hierarchical department structure
  - Manager assignment
  - Employee count tracking
  - Department activation/deactivation

### 4. attendance (Time Tracking)
- **Features:**
  - Clock in/out functionality
  - Automatic work hours calculation
  - Overtime tracking
  - Late arrival detection
  - Attendance status (present, absent, half-day, on-leave)
  - Automated absent marking (Celery task)

### 5. leaves (Leave Management)
- **Features:**
  - Multiple leave types
  - Leave balance tracking
  - Leave request workflow
  - Manager approval/rejection
  - Leave quota management
  - Annual leave allocation

### 6. projects (Project Management)
- **Features:**
  - Project creation and tracking
  - Employee assignment
  - Progress monitoring
  - Priority levels
  - Budget tracking
  - Project timeline
  - Status management

### 7. tasks (Task Management)
- **Features:**
  - Task creation and assignment
  - Status tracking
  - Priority management
  - Comments system
  - Audit trail (history)
  - Time estimation vs actual
  - Deadline monitoring
  - Progress tracking

### 8. payroll (Salary Management)
- **Features:**
  - Automated payroll generation
  - Salary calculations
  - Deductions (tax, insurance, PF)
  - Allowances and bonuses
  - Overtime pay
  - Payslip PDF generation
  - S3 storage integration
  - Email distribution

### 9. notifications (Communication)
- **Features:**
  - In-app notifications
  - Email notifications
  - Multiple notification types
  - Read/unread tracking
  - Action URLs
  - Notification preferences

### 10. reports (Analytics & Reporting)
- **Features:**
  - Attendance reports
  - Performance metrics
  - Project progress reports
  - Leave utilization
  - Payroll summaries
  - Dashboard statistics
  - Export to PDF/Excel

---

## 🛠️ Technology Stack Details

### Backend
- **Framework:** Django 4.2 (LTS)
- **API:** Django REST Framework 3.14
- **Authentication:** djangorestframework-simplejwt
- **Documentation:** drf-yasg (Swagger/OpenAPI)
- **CORS:** django-cors-headers

### Database
- **Primary:** PostgreSQL 15
- **ORM:** Django ORM
- **Migrations:** Django migrations

### Caching & Queue
- **Cache:** Redis 7
- **Task Queue:** Celery 5.3
- **Scheduler:** Celery Beat
- **Monitoring:** Flower

### Storage
- **Files:** AWS S3 (via django-storages + boto3)
- **Local Fallback:** WhiteNoise (static files)

### Email
- **SMTP:** Configurable (Gmail, SendGrid, etc.)
- **Templates:** Django templates

### Containerization
- **Docker:** Multi-stage builds
- **Orchestration:** Docker Compose

### Code Quality
- **Testing:** pytest + pytest-django
- **Coverage:** coverage.py
- **Fixtures:** factory-boy + Faker

---

## 📈 Code Statistics (Estimated)

- **Total Lines of Code:** ~15,000+
- **Models:** 18 database models
- **API Endpoints:** 80+ endpoints
- **Celery Tasks:** 15+ scheduled/async tasks
- **Test Cases:** TBD (to be written)

---

## 🔄 Development Workflow

1. **Feature Development:**
   - Create branch from `main`
   - Implement feature
   - Write tests
   - Run migrations
   - Test locally
   - Submit PR

2. **Code Review:**
   - Automated CI checks
   - Peer review
   - Testing validation

3. **Deployment:**
   - Merge to `main`
   - Auto-deploy to staging
   - Manual deploy to production

---

## 📝 Coding Standards

- **Python:** PEP 8
- **Comments:** Every line explained (as per requirements)
- **Docstrings:** For all classes and functions
- **Type Hints:** Where applicable
- **Naming:** Snake_case for variables/functions, PascalCase for classes

---

**This structure provides a complete, enterprise-grade workforce management system! 🚀**
