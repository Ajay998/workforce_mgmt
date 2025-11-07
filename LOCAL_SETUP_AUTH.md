# Local Setup Guide - User & Authentication System

## Prerequisites

Before starting, ensure you have:
- ✅ Python 3.11+ installed
- ✅ PostgreSQL 15+ installed and running
- ✅ Redis 7+ installed and running
- ✅ Git installed

---

## Step 1: Install PostgreSQL (if not installed)

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL service
sudo service postgresql start

# Check status
sudo service postgresql status
```

---

## Step 2: Create Database and User

```bash
# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL shell, run:
CREATE DATABASE workforce_db;
CREATE USER postgres WITH PASSWORD 'postgres123';
ALTER USER postgres WITH SUPERUSER;
GRANT ALL PRIVILEGES ON DATABASE workforce_db TO postgres;
\q
```

---

## Step 3: Install Redis (if not installed)

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# Start Redis service
sudo service redis-server start

# Check status
sudo service redis-server status

# Test Redis connection
redis-cli ping
# Should return: PONG
```

---

## Step 4: Clone/Navigate to Project

```bash
cd /home/flock/Documents/workforce_mgmt
```

---

## Step 5: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

---

## Step 6: Install Python Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# This installs:
# - Django 4.2.7
# - djangorestframework 3.14.0
# - djangorestframework-simplejwt 5.3.0
# - psycopg2-binary 2.9.9
# - celery 5.3.4
# - redis 5.0.1
# - python-decouple 3.8
# - drf-yasg 1.21.7
# And many more...
```

---

## Step 7: Configure Environment Variables

```bash
# Copy environment template
cp .env.example .env

# Edit .env file
nano .env
```

### Update these values in .env:

```env
# For local development
SECRET_KEY=your-very-secret-key-change-this
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Local database settings
DB_HOST=localhost
DB_PORT=5432
DB_NAME=workforce_db
DB_USER=postgres
DB_PASSWORD=postgres123

# Local Redis settings
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email settings (for testing, use console backend)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
# OR use Gmail SMTP for real emails:
# EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
# EMAIL_HOST=smtp.gmail.com
# EMAIL_PORT=587
# EMAIL_USE_TLS=True
# EMAIL_HOST_USER=your-email@gmail.com
# EMAIL_HOST_PASSWORD=your-app-password
# DEFAULT_FROM_EMAIL=noreply@workforcemgmt.com

# Application URLs
BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:8000
```

**Note:** For email testing, you can use:
1. **Console backend** (emails printed in terminal) - Already configured above
2. **Gmail SMTP** (real emails) - Need app password from Google
3. **Mailtrap** (testing service) - Free testing SMTP server

---

## Step 8: Run Database Migrations

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Create migrations for accounts app
python manage.py makemigrations accounts

# Apply all migrations
python manage.py migrate

# You should see:
# ✓ accounts.0001_initial
# ✓ auth, contenttypes, sessions, etc.
```

---

## Step 9: Create Superuser

```bash
# Create admin user for Django admin panel
python manage.py createsuperuser

# Enter details when prompted:
# Username: admin
# Email: admin@example.com
# Password: admin123 (or your choice)
# Password (again): admin123
```

---

## Step 10: Collect Static Files

```bash
# Collect static files for Django admin
python manage.py collectstatic --noinput
```

---

## Step 11: Start Development Server

Open **Terminal 1** for Django:

```bash
# Activate virtual environment
cd /home/flock/Documents/workforce_mgmt
source venv/bin/activate

# Start Django development server
python manage.py runserver

# Server will start at: http://localhost:8000
```

---

## Step 12: Start Celery Worker (for emails)

Open **Terminal 2** for Celery:

```bash
# Activate virtual environment
cd /home/flock/Documents/workforce_mgmt
source venv/bin/activate

# Start Celery worker
celery -A workforce_mgmt worker --loglevel=info

# You should see:
# ✓ celery@hostname ready.
# ✓ Task accounts.tasks.send_verification_email received
```

---

## Step 13: Start Celery Beat (optional - for scheduled tasks)

Open **Terminal 3** for Celery Beat:

```bash
# Activate virtual environment
cd /home/flock/Documents/workforce_mgmt
source venv/bin/activate

# Start Celery beat scheduler
celery -A workforce_mgmt beat --loglevel=info

# You should see scheduled tasks registered
```

---

## Step 14: Test the Application

### Access Points:

1. **Django Admin Panel**: http://localhost:8000/admin
   - Username: admin
   - Password: (your superuser password)

2. **Swagger API Docs**: http://localhost:8000/swagger/
   - Interactive API documentation
   - Test endpoints directly from browser

3. **ReDoc API Docs**: http://localhost:8000/redoc/
   - Alternative API documentation

---

## Step 15: Run Automated Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Make test script executable
chmod +x test_auth.py

# Run authentication tests
python test_auth.py

# You should see all 7 tests pass:
# ✓ TEST 1: User Registration
# ✓ TEST 2: User Login
# ✓ TEST 3: Get User Profile
# ✓ TEST 4: Update User Profile
# ✓ TEST 5: Refresh Access Token
# ✓ TEST 6: Password Reset Request
# ✓ TEST 7: User Logout
```

---

## Manual Testing with Swagger

1. Open http://localhost:8000/swagger/
2. Test endpoints in this order:

### 1. Register User
```
POST /api/accounts/auth/register/
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "role": "EMPLOYEE"
}
```

### 2. Login
```
POST /api/accounts/auth/login/
{
  "username": "johndoe",
  "password": "SecurePass123!"
}
```
**Copy the `access` token from response**

### 3. Get Profile (click Authorize button, paste token)
```
GET /api/accounts/profile/
Authorization: Bearer <your_access_token>
```

### 4. Update Profile
```
PUT /api/accounts/profile/
{
  "first_name": "John Updated",
  "phone_number": "+1234567890"
}
```

### 5. Change Password
```
POST /api/accounts/auth/change-password/
{
  "old_password": "SecurePass123!",
  "new_password": "NewSecurePass123!",
  "new_password_confirm": "NewSecurePass123!"
}
```

---

## Testing Email Functionality

### Option 1: Console Backend (Default)
Emails are printed in **Terminal 1** (Django server terminal).

Check the terminal output for verification emails and password reset emails.

### Option 2: Gmail SMTP (Real Emails)

1. Enable 2-Factor Authentication in your Gmail account
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Update .env file:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-16-char-app-password
DEFAULT_FROM_EMAIL=noreply@workforcemgmt.com
```

4. Restart Django server and Celery worker

---

## Troubleshooting

### Issue: Cannot connect to database
```bash
# Check PostgreSQL is running
sudo service postgresql status

# Test database connection
psql -U postgres -d workforce_db
# Enter password: postgres123
```

### Issue: Celery tasks not executing
```bash
# Check Redis is running
redis-cli ping
# Should return: PONG

# Check Celery worker terminal for errors
```

### Issue: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version
# Should be 3.11+
```

### Issue: Migration errors
```bash
# Check if migrations folder exists
ls accounts/migrations/

# Delete database and recreate (DEVELOPMENT ONLY!)
sudo -u postgres psql
DROP DATABASE workforce_db;
CREATE DATABASE workforce_db;
\q

# Run migrations again
python manage.py makemigrations
python manage.py migrate
```

---

## Features Implemented ✅

### 1. User Registration
- ✅ Create new user account
- ✅ Password validation
- ✅ Email uniqueness check
- ✅ Role-based registration (ADMIN, MANAGER, EMPLOYEE)
- ✅ Automatic verification email sent via Celery

### 2. Email Verification
- ✅ Email verification token generation
- ✅ Token expiration (24 hours)
- ✅ Verify email endpoint
- ✅ Resend verification email
- ✅ Welcome email after verification

### 3. User Login
- ✅ Username/Email + Password authentication
- ✅ JWT token generation (access + refresh)
- ✅ Token blacklisting on logout

### 4. JWT Authentication
- ✅ Access token (60 minutes lifetime)
- ✅ Refresh token (7 days lifetime)
- ✅ Token refresh endpoint
- ✅ Token verification endpoint

### 5. Password Management
- ✅ Change password (requires old password)
- ✅ Password reset request (sends email)
- ✅ Password reset confirmation (with token)
- ✅ Strong password validation

### 6. User Profile
- ✅ Get current user profile
- ✅ Update user profile
- ✅ Role-based access control

### 7. Role-Based Permissions
- ✅ IsAdminUser - Only admins
- ✅ IsManagerOrAdmin - Managers and admins
- ✅ IsOwnerOrAdmin - Owner or admin
- ✅ IsOwnerOrManagerOrAdmin - Owner, manager, or admin
- ✅ IsAuthenticatedAndActive - Active users only

### 8. Admin Panel
- ✅ User management interface
- ✅ Email verification token tracking
- ✅ Password reset token tracking
- ✅ User activation/deactivation
- ✅ Advanced search and filtering

### 9. API Documentation
- ✅ Swagger UI interactive docs
- ✅ ReDoc alternative docs
- ✅ JSON schema export

### 10. Celery Background Tasks
- ✅ Send verification email (async)
- ✅ Send password reset email (async)
- ✅ Send welcome email (async)
- ✅ Cleanup expired tokens (scheduled)

---

## Next Steps

After testing authentication, you can add:
1. **Employee Management** - Create employee profiles
2. **Department Management** - Organizational structure
3. **Attendance System** - Clock in/out functionality
4. **Leave Management** - Apply and approve leaves
5. **Project & Task Management** - Assign and track work
6. **Payroll System** - Salary calculations
7. **Reports & Analytics** - Performance metrics

---

## Quick Commands Reference

```bash
# Start everything
source venv/bin/activate
python manage.py runserver  # Terminal 1
celery -A workforce_mgmt worker --loglevel=info  # Terminal 2
celery -A workforce_mgmt beat --loglevel=info  # Terminal 3

# Run tests
python test_auth.py

# Create superuser
python manage.py createsuperuser

# Make migrations
python manage.py makemigrations
python manage.py migrate

# Django shell
python manage.py shell

# Check for issues
python manage.py check
```

---

## Success Criteria ✅

Your authentication system is working if:
- ✅ User can register and receive verification email
- ✅ User can login and receive JWT tokens
- ✅ User can access protected endpoints with token
- ✅ User can update their profile
- ✅ User can change password
- ✅ User can request and complete password reset
- ✅ Admin can manage users in admin panel
- ✅ Swagger documentation is accessible
- ✅ Celery tasks are processing emails

---

**Congratulations! Your User & Authentication System is now running locally! 🎉**
