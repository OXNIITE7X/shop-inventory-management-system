from accounts.roles import is_manager


def user_roles(request):
    return {
        'is_manager': is_manager(request.user),
    }