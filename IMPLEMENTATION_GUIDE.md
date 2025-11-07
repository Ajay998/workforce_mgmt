# Workforce Management System - Implementation Guide

## 🎯 Current Status

✅ **COMPLETED:**
- Project structure and Docker configuration
- Django settings with production-ready configuration
- All Django apps created (10 modules)
- Celery configuration with scheduled tasks
- All database models with comprehensive comments
- Environment configuration (.env)
- README documentation

## 📝 Next Steps Implementation Guide

### Phase 1: Complete Core Setup ⚙️

#### Step 1.1: Install Dependencies and Run Migrations

```bash
# Navigate to project directory
cd /home/flock/Documents/workforce_mgmt

# Install all Python dependencies
source venv/bin/activate
pip install -r requirements.txt

# Make migrations for all apps
python manage.py makemigrations accounts
python manage.py makemigrations employees
python manage.py makemigrations departments
python manage.py makemigrations attendance
python manage.py makemigrations leaves
python manage.py makemigrations projects
python manage.py makemigrations tasks
python manage.py makemigrations payroll
python manage.py makemigrations notifications
python manage.py makemigrations reports

# Run all migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

#### Step 1.2: Register Models in Admin

Create `admin.py` for each app to enable Django admin interface.

**Example: accounts/admin.py**
```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, PasswordResetToken, EmailVerificationToken

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_email_verified']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone_number', 'is_email_verified', 'profile_picture')}),
    )

@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'expires_at', 'used']
    list_filter = ['used', 'created_at']
    search_fields = ['user__username', 'user__email']

@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'expires_at', 'verified']
    list_filter = ['verified', 'created_at']
    search_fields = ['user__username', 'user__email']
```

Repeat similar patterns for all other apps.

---

### Phase 2: Implement Serializers 📦

#### Step 2.1: Create Base Serializers

**accounts/serializers.py**
```python
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                  'role', 'phone_number', 'profile_picture', 'is_active', 
                  'created_at']
        read_only_fields = ['id', 'created_at']

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 
                  'first_name', 'last_name', 'phone_number']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords don't match"})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user

class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
```

Create similar serializers for all models in their respective apps.

---

### Phase 3: Create API Views and ViewSets 🔌

#### Step 3.1: Authentication Views

**accounts/views.py**
```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User
from .serializers import UserSerializer, UserRegistrationSerializer, UserLoginSerializer

class AuthViewSet(viewsets.GenericViewSet):
    """ViewSet for authentication endpoints"""
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """Register a new user"""
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # TODO: Send email verification
        
        return Response({
            'message': 'Registration successful. Please verify your email.',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """User login"""
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )
        
        if not user:
            return Response({'error': 'Invalid credentials'}, 
                          status=status.HTTP_401_UNAUTHORIZED)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data
        })
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """User logout"""
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logout successful'})
        except Exception:
            return Response({'error': 'Invalid token'}, 
                          status=status.HTTP_400_BAD_REQUEST)
```

#### Step 3.2: Create ViewSets for Other Models

Follow similar patterns for Employee, Department, Attendance, Leave, Project, Task, Payroll, and Notification viewsets.

---

### Phase 4: Configure URL Routing 🌐

#### Step 4.1: Create App URL Configurations

**accounts/urls.py**
```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuthViewSet

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')

urlpatterns = [
    path('', include(router.urls)),
]
```

#### Step 4.2: Main URL Configuration

**workforce_mgmt/urls.py**
```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger schema configuration
schema_view = get_schema_view(
    openapi.Info(
        title="Workforce Management API",
        default_version='v1',
        description="Complete API documentation for Workforce Management System",
        contact=openapi.Contact(email="admin@workforcemgmt.com"),
        license=openapi.License(name="Proprietary"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/accounts/', include('accounts.urls')),
    path('api/employees/', include('employees.urls')),
    path('api/departments/', include('departments.urls')),
    path('api/attendance/', include('attendance.urls')),
    path('api/leaves/', include('leaves.urls')),
    path('api/projects/', include('projects.urls')),
    path('api/tasks/', include('tasks.urls')),
    path('api/payroll/', include('payroll.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/reports/', include('reports.urls')),
    
    # Swagger documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

### Phase 5: Implement Celery Tasks 🔄

#### Step 5.1: Create Task Files

**attendance/tasks.py**
```python
from celery import shared_task
from django.utils import timezone
from .models import Attendance
from employees.models import Employee

@shared_task
def mark_absent_employees():
    """
    Daily task to mark employees as absent if they didn't clock in
    Runs at 23:59 every day
    """
    today = timezone.now().date()
    
    # Get all active employees
    employees = Employee.objects.filter(is_active=True)
    
    for employee in employees:
        # Check if attendance record exists for today
        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={
                'status': Attendance.AttendanceStatus.ABSENT,
                'notes': 'Auto-marked absent (no clock-in)'
            }
        )
        
        # If record exists but no clock-in, mark as absent
        if not created and not attendance.clock_in:
            attendance.status = Attendance.AttendanceStatus.ABSENT
            attendance.notes = 'Auto-marked absent (no clock-in)'
            attendance.save()
    
    return f"Marked absent for {employees.count()} employees"
```

**payroll/tasks.py**
```python
from celery import shared_task
from django.utils import timezone
from .models import Payroll
from employees.models import Employee
from attendance.models import Attendance
from leaves.models import Leave

@shared_task
def generate_monthly_payroll():
    """
    Monthly task to generate payroll for all employees
    Runs on 1st of every month at 00:00
    """
    now = timezone.now()
    # Generate for previous month
    month = now.month - 1 if now.month > 1 else 12
    year = now.year if now.month > 1 else now.year - 1
    
    employees = Employee.objects.filter(
        employment_status=Employee.EmploymentStatus.ACTIVE
    )
    
    generated_count = 0
    
    for employee in employees:
        # Check if payroll already exists
        if Payroll.objects.filter(employee=employee, month=month, year=year).exists():
            continue
        
        # Calculate attendance days
        attendance_records = Attendance.objects.filter(
            employee=employee,
            date__month=month,
            date__year=year
        )
        
        days_present = attendance_records.filter(
            status=Attendance.AttendanceStatus.PRESENT
        ).count()
        
        days_on_leave = attendance_records.filter(
            status=Attendance.AttendanceStatus.ON_LEAVE
        ).count()
        
        # Create payroll record
        payroll = Payroll.objects.create(
            employee=employee,
            month=month,
            year=year,
            basic_salary=employee.salary,
            days_present=days_present,
            days_on_leave=days_on_leave,
            status=Payroll.PayrollStatus.PROCESSED
        )
        
        generated_count += 1
    
    return f"Generated payroll for {generated_count} employees"
```

Create similar task files for notifications, leaves, and reports.

---

### Phase 6: Implement Permissions 🔐

**Create accounts/permissions.py**
```python
from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    """Permission class for admin-only access"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_admin

class IsManagerOrAdmin(permissions.BasePermission):
    """Permission class for manager and admin access"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_admin or request.user.is_manager
        )

class IsOwnerOrAdmin(permissions.BasePermission):
    """Permission class for owner or admin access"""
    
    def has_object_permission(self, request, view, obj):
        # Admin has full access
        if request.user.is_admin:
            return True
        
        # Check if user owns the object
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'employee') and hasattr(obj.employee, 'user'):
            return obj.employee.user == request.user
        
        return False

class IsOwnerOrManagerOrAdmin(permissions.BasePermission):
    """Permission class for owner, manager, or admin access"""
    
    def has_object_permission(self, request, view, obj):
        # Admin or Manager has full access
        if request.user.is_admin or request.user.is_manager:
            return True
        
        # Check if user owns the object
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'employee') and hasattr(obj.employee, 'user'):
            return obj.employee.user == request.user
        
        return False
```

---

### Phase 7: Testing 🧪

#### Step 7.1: Create Test Files

**accounts/tests.py**
```python
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import User

class UserModelTest(TestCase):
    """Test User model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            role=User.Role.EMPLOYEE
        )
    
    def test_user_creation(self):
        """Test user is created correctly"""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.check_password('testpass123'))
        self.assertEqual(self.user.role, User.Role.EMPLOYEE)
    
    def test_user_role_properties(self):
        """Test role property methods"""
        self.assertTrue(self.user.is_employee)
        self.assertFalse(self.user.is_admin)
        self.assertFalse(self.user.is_manager)

class AuthAPITest(APITestCase):
    """Test authentication APIs"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_user_registration(self):
        """Test user registration endpoint"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'NewPass123!',
            'password_confirm': 'NewPass123!',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post('/api/accounts/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
    
    def test_user_login(self):
        """Test user login endpoint"""
        # Create user first
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Attempt login
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post('/api/accounts/auth/login/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
```

---

### Phase 8: Run and Test the Application 🚀

```bash
# Step 1: Start Docker services
docker-compose up -d

# Step 2: Check logs
docker-compose logs -f web

# Step 3: Access the application
# Web: http://localhost:8000
# Admin: http://localhost:8000/admin
# Swagger: http://localhost:8000/swagger/
# Flower (Celery): http://localhost:5555

# Step 4: Run tests
docker-compose exec web pytest

# Step 5: Check Celery tasks
docker-compose logs celery
docker-compose logs celery-beat
```

---

## 🔍 Verification Checklist

- [ ] All migrations run successfully
- [ ] Admin interface accessible
- [ ] Can create users via API
- [ ] JWT authentication works
- [ ] All CRUD operations functional
- [ ] Celery workers running
- [ ] Scheduled tasks executing
- [ ] Swagger documentation accessible
- [ ] Tests passing
- [ ] Email sending configured (SMTP)
- [ ] AWS S3 configured for file uploads

---

## 📚 Additional Enhancements

### Optional Features to Add:

1. **Two-Factor Authentication (2FA)**
2. **Advanced Analytics Dashboard**
3. **Real-time Notifications (WebSockets)**
4. **Mobile API Optimization**
5. **Bulk Import/Export**
6. **Advanced Search with Elasticsearch**
7. **Audit Log for All Changes**
8. **Multi-tenancy Support**
9. **Integration with HR Systems**
10. **Biometric Attendance Integration**

---

## 🆘 Troubleshooting

### Common Issues:

**1. Database Connection Error**
```bash
# Check if PostgreSQL is running
docker-compose ps
# Restart database
docker-compose restart db
```

**2. Celery Not Running**
```bash
# Check Celery logs
docker-compose logs celery
# Restart Celery
docker-compose restart celery celery-beat
```

**3. Import Errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**4. Migration Issues**
```bash
# Reset migrations (CAUTION: Development only!)
python manage.py migrate --fake
python manage.py migrate
```

---

## 📞 Next Steps

**Continue with:**
1. Complete all admin.py files
2. Complete all serializers.py files
3. Complete all views.py files
4. Complete all urls.py files
5. Complete all tasks.py files
6. Write comprehensive tests
7. Setup CI/CD pipeline
8. Deploy to production

**Good luck with your professional Workforce Management System! 🎉**
