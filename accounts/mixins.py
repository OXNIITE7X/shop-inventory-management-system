from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from accounts.roles import is_manager, is_staff_member


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return is_staff_member(self.request.user)


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return is_manager(self.request.user)