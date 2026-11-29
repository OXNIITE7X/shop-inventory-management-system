from rest_framework.permissions import BasePermission


class IsManagerOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        is_manager = (
            user.is_superuser or
            user.groups.filter(name='Manager').exists()
        )

        if is_manager:
            return True

        return request.method in ['GET', 'HEAD', 'OPTIONS']