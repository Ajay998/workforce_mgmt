# Workforce Management System - Quick Start Guide

## 🚀 Get Started in 5 Minutes!

### Prerequisites Checklist
- [ ] Python 3.11+ installed
- [ ] Docker & Docker Compose installed (optional but recommended)
- [ ] Git installed
- [ ] PostgreSQL 15+ (if not using Docker)
- [ ] Redis 7+ (if not using Docker)

---

## Option 1: Docker Setup (Recommended) 🐳

### Step 1: Navigate to Project
```bash
cd /home/flock/Documents/workforce_mgmt
```

### Step 2: Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your credentials
nano .env
```

**Minimum required changes in .env:**
```env
SECRET_KEY=your-very-secret-key-here-change-this
DEBUG=True
DB_HOST=db
REDIS_URL=redis://redis:6379/0
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Step 3: Build and Start Containers
```bash
# Build Docker images
docker-compose build

# Start all services (database, redis, web, celery, flower)
docker-compose up -d

# Check if all services are running
docker-compose ps
```

### Step 4: Create Database Tables
```bash
# Run migrations inside web container
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
# Follow prompts: username, email, password
```

### Step 5: Access the Application
- **Admin Panel:** http://localhost:8000/admin
- **API Root:** http://localhost:8000/api/
- **Swagger Docs:** http://localhost:8000/swagger/
- **Flower (Celery):** http://localhost:5555

### Step 6: Test API Endpoints
```bash
# Test registration endpoint
curl -X POST http://localhost:8000/api/accounts/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "User"
  }'
```

---

## Option 2: Local Development Setup 💻

### Step 1: Setup Virtual Environment
```bash
cd /home/flock/Documents/workforce_mgmt

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2: Install Dependencies
```bash
# Install all Python packages
pip install -r requirements.txt
```

### Step 3: Setup PostgreSQL Database
```bash
# Install PostgreSQL (if not installed)
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL
sudo service postgresql start

# Create database and user
sudo -u postgres psql <<EOF
CREATE DATABASE workforce_db;
CREATE USER postgres WITH PASSWORD 'postgres123';
GRANT ALL PRIVILEGES ON DATABASE workforce_db TO postgres;
\q
EOF
```

### Step 4: Setup Redis
```bash
# Install Redis
sudo apt-get install redis-server

# Start Redis
sudo service redis-server start

# Test Redis
redis-cli ping  # Should return "PONG"
```

### Step 5: Configure Environment
```bash
# Copy and edit environment file
cp .env.example .env
nano .env
```

**Update for local development:**
```env
SECRET_KEY=your-very-secret-key-here
DEBUG=True
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
```

### Step 6: Run Migrations
```bash
# Activate virtual environment if not already
source venv/bin/activate

# Create migrations for all apps
python manage.py makemigrations accounts employees departments attendance leaves projects tasks payroll notifications reports

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Step 7: Start Development Server
```bash
# Terminal 1: Django development server
python manage.py runserver

# Terminal 2: Celery worker
celery -A workforce_mgmt worker --loglevel=info

# Terminal 3: Celery beat (scheduler)
celery -A workforce_mgmt beat --loglevel=info

# Terminal 4 (Optional): Flower monitoring
celery -A workforce_mgmt flower
```

### Step 8: Access the Application
- **Development Server:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin
- **Swagger Docs:** http://localhost:8000/swagger/

---

## 🎯 Next Steps After Setup

### 1. Create Initial Data (via Admin Panel)

1. **Login to Admin:** http://localhost:8000/admin
   - Username: (your superuser username)
   - Password: (your superuser password)

2. **Create Departments:**
   - Engineering, HR, Finance, Sales, Marketing

3. **Create Leave Types:**
   - Casual Leave (CL): 12 days/year
   - Sick Leave (SL): 10 days/year
   - Paid Leave (PL): 15 days/year

4. **Create Users:**
   - Create manager users (role: MANAGER)
   - Create employee users (role: EMPLOYEE)

5. **Create Employee Profiles:**
   - Link users to employee profiles
   - Assign departments
   - Set salaries

### 2. Test Core Functionality

#### Test Authentication
```bash
# Register new user
curl -X POST http://localhost:8000/api/accounts/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'

# Login
curl -X POST http://localhost:8000/api/accounts/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

#### Test Clock In/Out
```bash
# Clock in (replace TOKEN with your JWT access token)
curl -X POST http://localhost:8000/api/attendance/clock-in/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"notes": "Starting work"}'

# Clock out
curl -X POST http://localhost:8000/api/attendance/clock-out/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"notes": "End of day"}'
```

### 3. Explore Swagger Documentation

Visit http://localhost:8000/swagger/ for interactive API documentation:
- Browse all endpoints
- Test APIs directly from browser
- View request/response schemas
- Authenticate with JWT token

### 4. Monitor Celery Tasks

Visit http://localhost:5555 (Flower) to:
- View active/scheduled tasks
- Monitor task execution
- Check task history
- View worker status

---

## 🔧 Common Commands

### Docker Commands
```bash
# View logs
docker-compose logs -f web
docker-compose logs -f celery

# Restart services
docker-compose restart web
docker-compose restart celery

# Stop all services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Access Django shell
docker-compose exec web python manage.py shell

# Run tests
docker-compose exec web pytest
```

### Local Development Commands
```bash
# Activate environment
source venv/bin/activate

# Make migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Django shell
python manage.py shell

# Run tests
pytest

# Check for issues
python manage.py check

# Database shell
python manage.py dbshell
```

---

## 📊 Verify Installation

### Checklist
- [ ] Admin panel accessible
- [ ] Can create users
- [ ] Can login and get JWT tokens
- [ ] Swagger documentation works
- [ ] Celery worker running
- [ ] Celery beat running
- [ ] Flower monitoring accessible
- [ ] Can create employees
- [ ] Can clock in/out
- [ ] Can apply for leave
- [ ] Can create projects/tasks

---

## 🐛 Troubleshooting

### Issue: Cannot connect to database
```bash
# Check PostgreSQL is running
sudo service postgresql status  # Local
docker-compose ps  # Docker

# Check database exists
psql -U postgres -l  # Local
docker-compose exec db psql -U postgres -l  # Docker
```

### Issue: Celery tasks not running
```bash
# Check Redis is running
redis-cli ping  # Local
docker-compose exec redis redis-cli ping  # Docker

# Check Celery worker logs
docker-compose logs celery
```

### Issue: Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.11+
```

### Issue: Migration errors
```bash
# Reset migrations (DEVELOPMENT ONLY!)
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete
python manage.py makemigrations
python manage.py migrate
```

---

## 🎓 Learning Resources

### Documentation Files in Project
- **README.md** - Overview and setup
- **IMPLEMENTATION_GUIDE.md** - Detailed implementation steps
- **API_DOCUMENTATION.md** - Complete API reference
- **PROJECT_STRUCTURE.md** - Codebase structure

### External Resources
- Django: https://docs.djangoproject.com/
- DRF: https://www.django-rest-framework.org/
- Celery: https://docs.celeryproject.org/
- JWT: https://django-rest-framework-simplejwt.readthedocs.io/

---

## 📞 Support

For issues or questions:
1. Check documentation files
2. Review Swagger API docs
3. Check Django admin panel
4. Review Docker/Celery logs
5. Consult IMPLEMENTATION_GUIDE.md

---

## 🎉 You're All Set!

Your Workforce Management System is now running! Start building the remaining components following the IMPLEMENTATION_GUIDE.md.

**Happy Coding! 🚀**
