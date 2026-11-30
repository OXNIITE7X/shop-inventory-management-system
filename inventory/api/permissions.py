from rest_framework.permissions import BasePermission
from accounts.roles import is_manager, is_staff_member


class IsManagerOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        if not is_staff_member(user):
            return False

        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True

        return is_manager(user)