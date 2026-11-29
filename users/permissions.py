from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):
    """Sadece rolü ADMIN olan kullanıcılara izin verir."""
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'ADMIN'
        )

class IsEditorOrAdmin(BasePermission):
    """Rolü EDITOR veya ADMIN olan kullanıcılara izin verir."""
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['ADMIN', 'EDITOR']
        )