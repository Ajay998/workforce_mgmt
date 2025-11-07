# Workforce Management System - API Documentation

## 📖 Table of Contents

1. [Authentication](#authentication)
2. [Users & Employees](#users--employees)
3. [Departments](#departments)
4. [Attendance](#attendance)
5. [Leave Management](#leave-management)
6. [Projects](#projects)
7. [Tasks](#tasks)
8. [Payroll](#payroll)
9. [Notifications](#notifications)
10. [Reports](#reports)

---

## 🔐 Authentication

All API endpoints (except registration and login) require JWT authentication.

### Headers

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Register User

```http
POST /api/accounts/auth/register/
```

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone_number": "+1234567890"
}
```

**Response (201 Created):**
```json
{
  "message": "Registration successful. Please verify your email.",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "EMPLOYEE",
    "created_at": "2025-11-07T10:30:00Z"
  }
}
```

### Login

```http
POST /api/accounts/auth/login/
```

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "EMPLOYEE"
  }
}
```

### Logout

```http
POST /api/accounts/auth/logout/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200 OK):**
```json
{
  "message": "Logout successful"
}
```

### Refresh Token

```http
POST /api/accounts/auth/token/refresh/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

## 👥 Users & Employees

### Get Current User Profile

```http
GET /api/accounts/profile/
```

**Response (200 OK):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "EMPLOYEE",
  "phone_number": "+1234567890",
  "is_email_verified": true,
  "profile_picture": "https://s3.amazonaws.com/...",
  "created_at": "2025-11-07T10:30:00Z"
}
```

### List Employees

```http
GET /api/employees/?page=1&page_size=20
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `search` (string): Search by name, email, or employee_id
- `department` (int): Filter by department ID
- `employment_status` (string): Filter by status (ACTIVE, INACTIVE, etc.)
- `ordering` (string): Sort by field (e.g., `-joining_date`)

**Response (200 OK):**
```json
{
  "count": 100,
  "next": "http://localhost:8000/api/employees/?page=2",
  "previous": null,
  "results": [
    {
      "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe"
      },
      "employee_id": "EMP001",
      "department": {
        "id": 1,
        "name": "Engineering",
        "code": "ENG"
      },
      "designation": "Senior Software Engineer",
      "joining_date": "2023-01-15",
      "employment_status": "ACTIVE",
      "salary": "75000.00",
      "years_of_service": 2,
      "age": 30
    }
  ]
}
```

### Create Employee

```http
POST /api/employees/
```

**Request Body:**
```json
{
  "user": 1,
  "employee_id": "EMP001",
  "department": 1,
  "designation": "Senior Software Engineer",
  "joining_date": "2023-01-15",
  "salary": "75000.00",
  "bank_account_number": "1234567890",
  "bank_name": "Chase Bank",
  "emergency_contact_name": "Jane Doe",
  "emergency_contact_phone": "+1234567891",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "country": "USA",
  "postal_code": "10001",
  "date_of_birth": "1995-05-15",
  "gender": "M"
}
```

**Response (201 Created):** Returns created employee object

### Update Employee

```http
PUT /api/employees/{id}/
PATCH /api/employees/{id}/
```

### Delete Employee

```http
DELETE /api/employees/{id}/
```

---

## 🏢 Departments

### List Departments

```http
GET /api/departments/
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Engineering",
    "code": "ENG",
    "description": "Software development team",
    "manager": {
      "id": 5,
      "username": "manager_john",
      "first_name": "John",
      "last_name": "Manager"
    },
    "parent_department": null,
    "employee_count": 25,
    "is_active": true
  }
]
```

### Create Department

```http
POST /api/departments/
```

**Request Body:**
```json
{
  "name": "Engineering",
  "code": "ENG",
  "description": "Software development team",
  "manager": 5,
  "parent_department": null
}
```

### Get Department Employees

```http
GET /api/departments/{id}/employees/
```

---

## ⏰ Attendance

### Clock In

```http
POST /api/attendance/clock-in/
```

**Request Body:**
```json
{
  "notes": "Starting work"
}
```

**Response (201 Created):**
```json
{
  "id": 123,
  "employee": {
    "employee_id": "EMP001",
    "user": {
      "first_name": "John",
      "last_name": "Doe"
    }
  },
  "date": "2025-11-07",
  "clock_in": "2025-11-07T09:00:00Z",
  "clock_out": null,
  "status": "PRESENT",
  "work_hours": "0.00"
}
```

### Clock Out

```http
POST /api/attendance/clock-out/
```

**Request Body:**
```json
{
  "notes": "End of day"
}
```

**Response (200 OK):**
```json
{
  "id": 123,
  "clock_in": "2025-11-07T09:00:00Z",
  "clock_out": "2025-11-07T18:00:00Z",
  "work_hours": "9.00",
  "overtime_hours": "1.00",
  "status": "PRESENT"
}
```

### Get My Attendance

```http
GET /api/attendance/my-attendance/?start_date=2025-11-01&end_date=2025-11-07
```

**Response (200 OK):**
```json
{
  "summary": {
    "total_days": 7,
    "present": 5,
    "absent": 1,
    "on_leave": 1,
    "total_work_hours": "40.00",
    "average_work_hours": "8.00"
  },
  "records": [
    {
      "date": "2025-11-07",
      "clock_in": "2025-11-07T09:00:00Z",
      "clock_out": "2025-11-07T18:00:00Z",
      "work_hours": "9.00",
      "status": "PRESENT"
    }
  ]
}
```

### Get Attendance Summary (Manager/Admin)

```http
GET /api/attendance/summary/?department=1&month=11&year=2025
```

---

## 🏖️ Leave Management

### Apply for Leave

```http
POST /api/leaves/
```

**Request Body:**
```json
{
  "leave_type": 1,
  "start_date": "2025-11-15",
  "end_date": "2025-11-17",
  "reason": "Family vacation",
  "attachment": null
}
```

**Response (201 Created):**
```json
{
  "id": 45,
  "employee": {
    "employee_id": "EMP001",
    "user": {
      "first_name": "John",
      "last_name": "Doe"
    }
  },
  "leave_type": {
    "id": 1,
    "name": "Casual Leave",
    "code": "CL"
  },
  "start_date": "2025-11-15",
  "end_date": "2025-11-17",
  "days": "3.0",
  "reason": "Family vacation",
  "status": "PENDING",
  "created_at": "2025-11-07T10:00:00Z"
}
```

### List My Leaves

```http
GET /api/leaves/my-leaves/?status=PENDING
```

### Approve Leave (Manager/Admin)

```http
POST /api/leaves/{id}/approve/
```

**Request Body:**
```json
{
  "approval_comments": "Approved. Enjoy your vacation!"
}
```

**Response (200 OK):**
```json
{
  "id": 45,
  "status": "APPROVED",
  "approved_by": {
    "username": "manager_john",
    "first_name": "John"
  },
  "approved_at": "2025-11-07T10:30:00Z",
  "approval_comments": "Approved. Enjoy your vacation!"
}
```

### Reject Leave (Manager/Admin)

```http
POST /api/leaves/{id}/reject/
```

**Request Body:**
```json
{
  "approval_comments": "Insufficient leave balance"
}
```

### Get Leave Balance

```http
GET /api/leaves/balance/
```

**Response (200 OK):**
```json
[
  {
    "leave_type": {
      "name": "Casual Leave",
      "code": "CL"
    },
    "year": 2025,
    "total_allocated": "12.0",
    "consumed": "5.0",
    "remaining": "7.0"
  },
  {
    "leave_type": {
      "name": "Sick Leave",
      "code": "SL"
    },
    "year": 2025,
    "total_allocated": "10.0",
    "consumed": "2.0",
    "remaining": "8.0"
  }
]
```

### Pending Approvals (Manager/Admin)

```http
GET /api/leaves/pending-approvals/
```

---

## 📊 Projects

### List Projects

```http
GET /api/projects/?status=IN_PROGRESS
```

**Response (200 OK):**
```json
{
  "count": 10,
  "results": [
    {
      "id": 1,
      "name": "Mobile App Development",
      "code": "PROJ001",
      "description": "Develop iOS and Android applications",
      "manager": {
        "username": "project_manager",
        "first_name": "Alice"
      },
      "department": {
        "name": "Engineering",
        "code": "ENG"
      },
      "status": "IN_PROGRESS",
      "priority": "HIGH",
      "progress_percentage": 65,
      "start_date": "2025-01-01",
      "end_date": "2025-12-31",
      "employee_count": 8,
      "task_count": 45,
      "completed_task_count": 29,
      "is_overdue": false
    }
  ]
}
```

### Create Project

```http
POST /api/projects/
```

**Request Body:**
```json
{
  "name": "Mobile App Development",
  "code": "PROJ001",
  "description": "Develop iOS and Android applications",
  "manager": 5,
  "department": 1,
  "start_date": "2025-01-01",
  "end_date": "2025-12-31",
  "priority": "HIGH",
  "budget": "500000.00"
}
```

### Assign Employees to Project

```http
POST /api/projects/{id}/assign-employees/
```

**Request Body:**
```json
{
  "employee_ids": [1, 2, 3, 4, 5]
}
```

### Get Project Tasks

```http
GET /api/projects/{id}/tasks/
```

### Get Project Progress Report

```http
GET /api/projects/{id}/progress/
```

---

## ✅ Tasks

### List Tasks

```http
GET /api/tasks/?assigned_to=1&status=TODO&priority=HIGH
```

**Response (200 OK):**
```json
{
  "count": 25,
  "results": [
    {
      "id": 101,
      "project": {
        "id": 1,
        "name": "Mobile App Development",
        "code": "PROJ001"
      },
      "title": "Implement user authentication",
      "description": "Add JWT-based authentication system",
      "assigned_to": {
        "employee_id": "EMP001",
        "user": {
          "first_name": "John",
          "last_name": "Doe"
        }
      },
      "created_by": {
        "username": "manager_alice",
        "first_name": "Alice"
      },
      "status": "TODO",
      "priority": "HIGH",
      "estimated_hours": "16.00",
      "actual_hours": "0.00",
      "progress": 0,
      "start_date": "2025-11-08",
      "due_date": "2025-11-15",
      "is_overdue": false,
      "time_remaining": 8,
      "tags": "auth,security,backend"
    }
  ]
}
```

### Create Task

```http
POST /api/tasks/
```

**Request Body:**
```json
{
  "project": 1,
  "title": "Implement user authentication",
  "description": "Add JWT-based authentication system",
  "assigned_to": 1,
  "status": "TODO",
  "priority": "HIGH",
  "estimated_hours": "16.00",
  "start_date": "2025-11-08",
  "due_date": "2025-11-15",
  "tags": "auth,security,backend"
}
```

### Update Task Status

```http
POST /api/tasks/{id}/update-status/
```

**Request Body:**
```json
{
  "status": "IN_PROGRESS",
  "progress": 25
}
```

### Add Task Comment

```http
POST /api/tasks/{id}/comments/
```

**Request Body:**
```json
{
  "comment": "Started working on OAuth integration",
  "attachment": null
}
```

**Response (201 Created):**
```json
{
  "id": 12,
  "user": {
    "username": "john_doe",
    "first_name": "John"
  },
  "comment": "Started working on OAuth integration",
  "created_at": "2025-11-07T14:30:00Z"
}
```

### Get Task History

```http
GET /api/tasks/{id}/history/
```

**Response (200 OK):**
```json
[
  {
    "id": 5,
    "field_name": "status",
    "old_value": "TODO",
    "new_value": "IN_PROGRESS",
    "changed_by": {
      "username": "john_doe",
      "first_name": "John"
    },
    "changed_at": "2025-11-07T14:00:00Z",
    "change_description": "Status changed from TODO to IN_PROGRESS"
  }
]
```

### Get My Tasks

```http
GET /api/tasks/my-tasks/?status=IN_PROGRESS
```

---

## 💰 Payroll

### List Payroll Records

```http
GET /api/payroll/?year=2025&month=10
```

**Response (200 OK):**
```json
{
  "count": 50,
  "results": [
    {
      "id": 234,
      "employee": {
        "employee_id": "EMP001",
        "user": {
          "first_name": "John",
          "last_name": "Doe"
        }
      },
      "month": 10,
      "year": 2025,
      "period_display": "October 2025",
      "basic_salary": "75000.00",
      "allowances": "10000.00",
      "bonuses": "5000.00",
      "overtime_pay": "2000.00",
      "gross_salary": "92000.00",
      "total_deductions": "18400.00",
      "net_salary": "73600.00",
      "working_days": 22,
      "days_present": "20.0",
      "days_absent": "1.0",
      "days_on_leave": "1.0",
      "status": "PAID",
      "payment_date": "2025-11-01",
      "payslip_file": "https://s3.amazonaws.com/..."
    }
  ]
}
```

### Generate Payroll (Admin)

```http
POST /api/payroll/generate/
```

**Request Body:**
```json
{
  "month": 10,
  "year": 2025,
  "employee_ids": [1, 2, 3]  // Optional: specific employees
}
```

**Response (201 Created):**
```json
{
  "message": "Payroll generation initiated for 3 employees",
  "task_id": "celery-task-uuid"
}
```

### Download Payslip

```http
GET /api/payroll/{id}/download/
```

**Response:** PDF file download

### Get My Payslips

```http
GET /api/payroll/my-payslips/?year=2025
```

### Send Payslips via Email (Admin)

```http
POST /api/payroll/send-payslips/
```

**Request Body:**
```json
{
  "month": 10,
  "year": 2025
}
```

---

## 🔔 Notifications

### List My Notifications

```http
GET /api/notifications/?is_read=false
```

**Response (200 OK):**
```json
{
  "count": 15,
  "unread_count": 8,
  "results": [
    {
      "id": 456,
      "notification_type": "TASK_ASSIGNED",
      "title": "New Task Assigned",
      "message": "You have been assigned to task: Implement user authentication",
      "related_object_type": "Task",
      "related_object_id": 101,
      "action_url": "/tasks/101/",
      "is_read": false,
      "created_at": "2025-11-07T14:00:00Z"
    }
  ]
}
```

### Mark Notification as Read

```http
POST /api/notifications/{id}/mark-read/
```

**Response (200 OK):**
```json
{
  "id": 456,
  "is_read": true,
  "read_at": "2025-11-07T15:00:00Z"
}
```

### Mark All as Read

```http
POST /api/notifications/mark-all-read/
```

**Response (200 OK):**
```json
{
  "message": "All notifications marked as read",
  "count": 8
}
```

---

## 📈 Reports

### Attendance Report

```http
GET /api/reports/attendance/?start_date=2025-11-01&end_date=2025-11-07&department=1
```

**Response (200 OK):**
```json
{
  "summary": {
    "total_employees": 25,
    "average_attendance": 92.5,
    "total_present_days": 120,
    "total_absent_days": 10
  },
  "employees": [
    {
      "employee_id": "EMP001",
      "name": "John Doe",
      "days_present": 5,
      "days_absent": 1,
      "days_on_leave": 1,
      "attendance_percentage": 83.33
    }
  ]
}
```

### Employee Performance Report

```http
GET /api/reports/employee-performance/?employee=1&start_date=2025-01-01&end_date=2025-11-07
```

**Response (200 OK):**
```json
{
  "employee": {
    "employee_id": "EMP001",
    "name": "John Doe"
  },
  "period": "2025-01-01 to 2025-11-07",
  "metrics": {
    "tasks_assigned": 45,
    "tasks_completed": 38,
    "completion_rate": 84.44,
    "on_time_completion_rate": 92.11,
    "average_task_duration_days": 3.5,
    "total_work_hours": 1680,
    "overtime_hours": 48,
    "attendance_rate": 95.5,
    "leave_days_taken": 8
  },
  "tasks_breakdown": {
    "by_priority": {
      "URGENT": {"total": 8, "completed": 8},
      "HIGH": {"total": 15, "completed": 13},
      "MEDIUM": {"total": 18, "completed": 15},
      "LOW": {"total": 4, "completed": 2}
    },
    "by_status": {
      "COMPLETED": 38,
      "IN_PROGRESS": 5,
      "TODO": 2
    }
  }
}
```

### Project Progress Report

```http
GET /api/reports/project-progress/?project=1
```

### Admin Dashboard

```http
GET /api/reports/dashboard/
```

**Response (200 OK):**
```json
{
  "total_employees": 150,
  "active_employees": 145,
  "total_departments": 8,
  "active_projects": 12,
  "pending_leave_approvals": 5,
  "today_attendance": {
    "present": 140,
    "absent": 5,
    "on_leave": 3,
    "rate": 96.55
  },
  "monthly_payroll_status": {
    "processed": 145,
    "pending": 5,
    "total_amount": "10875000.00"
  },
  "task_statistics": {
    "total": 450,
    "completed": 320,
    "in_progress": 85,
    "overdue": 12
  }
}
```

---

## 🔧 Common Response Codes

- `200 OK`: Success
- `201 Created`: Resource created successfully
- `204 No Content`: Success with no response body
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

---

## 📄 Error Response Format

```json
{
  "error": "Error message",
  "details": {
    "field_name": ["Error description"]
  }
}
```

---

**For complete interactive API documentation, visit: http://localhost:8000/swagger/**
