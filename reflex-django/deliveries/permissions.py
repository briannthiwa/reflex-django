from functools import wraps
from django.core.exceptions import PermissionDenied
from .models import Delivery

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated or request.user.role not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorator

def can_view_delivery(user, delivery):
    return (
        user.is_superuser or
        user.role == 'ADMIN' or
        (user.role == 'RETAILER' and delivery.retailer_id == user.id) or
        (user.role == 'RIDER' and delivery.assigned_rider_id == user.id) or
        user.role == 'DISPATCHER'
    )
