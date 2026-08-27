from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied

def role_required(allowed_roles=None):
    """
    Decorator for views that checks whether a user has one of the allowed roles.
    Admins / superusers always have full access.
    """
    if allowed_roles is None:
        allowed_roles = []
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.warning(request, "Please log in to access this page.")
                return redirect('login')
            
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            try:
                user_role = request.user.userprofile.role
            except Exception:
                user_role = 'Patient'

            if user_role in allowed_roles or 'Admin' in allowed_roles and request.user.is_staff:
                return view_func(request, *args, **kwargs)
            
            messages.error(request, f"Access Denied: Your account role ({user_role}) does not have permission to view this resource.")
            return redirect('dashboard_redirect')
        return _wrapped_view
    return decorator

def admin_required(view_func):
    return role_required(['Admin'])(view_func)

def doctor_required(view_func):
    return role_required(['Doctor', 'Admin'])(view_func)

def patient_required(view_func):
    return role_required(['Patient', 'Admin'])(view_func)

def receptionist_required(view_func):
    return role_required(['Receptionist', 'Admin'])(view_func)

def lab_staff_required(view_func):
    return role_required(['Lab Staff', 'Admin'])(view_func)

def pharmacist_required(view_func):
    return role_required(['Pharmacist', 'Admin'])(view_func)

def staff_required(view_func):
    """Allows any hospital staff member (Admin, Doctor, Receptionist, Lab Staff, Pharmacist)"""
    return role_required(['Admin', 'Doctor', 'Receptionist', 'Lab Staff', 'Pharmacist'])(view_func)
