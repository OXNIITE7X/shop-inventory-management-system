from rest_framework.permissions import BasePermission
from .roles import is_manager, is_staff_member


class IsStaffMember(BasePermission):
    def has_permission(self, request, view):
        return is_staff_member(request.user)


class IsManager(BasePermission):
    def has_permission(self, request, view):
        return is_manager(request.user)