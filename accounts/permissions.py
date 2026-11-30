from rest_framework.permissions import BasePermission

from accounts.roles import is_manager, is_staff_member


class IsStaffMember(BasePermission):
    def has_permission(self, request, view):
        return is_staff_member(request.user)


class IsManager(BasePermission):
    def has_permission(self, request, view):
        return is_manager(request.user)


class IsManagerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if not is_staff_member(request.user):
            return False

        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True

        return is_manager(request.user)