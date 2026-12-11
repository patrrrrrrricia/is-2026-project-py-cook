from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):
    message='Doar administratorii au acces aici!'

    def has_permission(self, request, view):
        #trece doar cine e logat si are rolul admin
        return bool(request.user and request.user.is_authenticated and request.user.rol=='admin')