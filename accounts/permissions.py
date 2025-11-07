# Import Django REST Framework permissions base class
from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    Custom permission class to allow only Admin users
    Checks if the user has role 'ADMIN'
    """
    
    # Define custom permission message shown when access is denied
    message = "Only admin users can perform this action."
    
    def has_permission(self, request, view):
        """
        Check if user has admin permissions
        Returns True if user is authenticated and has ADMIN role
        """
        # Check if user is authenticated and is an admin
        return request.user and request.user.is_authenticated and request.user.is_admin


class IsManagerOrAdmin(permissions.BasePermission):
    """
    Custom permission class to allow Manager and Admin users
    Checks if the user has role 'MANAGER' or 'ADMIN'
    """
    
    # Define custom permission message
    message = "Only managers and admins can perform this action."
    
    def has_permission(self, request, view):
        """
        Check if user has manager or admin permissions
        Returns True if user is authenticated and has MANAGER or ADMIN role
        """
        # Check if user is authenticated and is a manager or admin
        return (
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_manager or request.user.is_admin)
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission class to allow object owner or Admin
    Object-level permission to only allow owners of an object or admins to access it
    """
    
    # Define custom permission message
    message = "You can only access your own data unless you are an admin."
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is the owner of the object or an admin
        Returns True if user is admin or owns the object
        """
        # Check if user is admin (admins can access everything)
        if request.user.is_admin:
            return True
        
        # Check if object has a 'user' attribute (for models with user FK)
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # Check if object is the user itself (for User model)
        if obj == request.user:
            return True
        
        # Check if object has an 'employee' attribute and user is that employee's user
        if hasattr(obj, 'employee'):
            return obj.employee.user == request.user
        
        # Default to False if none of the above conditions match
        return False


class IsOwnerOrManagerOrAdmin(permissions.BasePermission):
    """
    Custom permission class to allow object owner, their manager, or Admin
    Object-level permission for owner, reporting manager, or admin access
    """
    
    # Define custom permission message
    message = "You can only access your own data, your team's data (if manager), or any data (if admin)."
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is the owner, their manager, or an admin
        Returns True if user is admin, manager of the user, or owns the object
        """
        # Check if user is admin (admins can access everything)
        if request.user.is_admin:
            return True
        
        # Check if object has a 'user' attribute
        if hasattr(obj, 'user'):
            # Check if user owns the object
            if obj.user == request.user:
                return True
            
            # Check if user is a manager and manages the object's user
            if request.user.is_manager:
                # Check if object's user has an employee profile
                if hasattr(obj.user, 'employee'):
                    # Check if current user is the reporting manager
                    return obj.user.employee.reporting_manager == request.user.employee
        
        # Check if object is the user itself
        if obj == request.user:
            return True
        
        # Check if object has an 'employee' attribute
        if hasattr(obj, 'employee'):
            # Check if user is the employee
            if obj.employee.user == request.user:
                return True
            
            # Check if user is a manager and manages this employee
            if request.user.is_manager and hasattr(request.user, 'employee'):
                return obj.employee.reporting_manager == request.user.employee
        
        # Default to False if none of the above conditions match
        return False


class IsAuthenticatedAndActive(permissions.BasePermission):
    """
    Custom permission class to allow only authenticated and active users
    Checks if user is authenticated and has is_active=True
    """
    
    # Define custom permission message
    message = "Your account is not active. Please contact administrator."
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated and active
        Returns True if user is authenticated and active
        """
        # Check if user is authenticated and active
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_active
        )
