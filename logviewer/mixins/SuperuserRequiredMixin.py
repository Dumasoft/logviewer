from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class SuperuserRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
	"""Solo los superusuarios ven los logs: al anónimo se le pide entrar y al resto se le da un 403."""

	def test_func(self):
		return self.request.user.is_superuser
