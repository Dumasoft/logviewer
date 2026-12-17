from django.http import JsonResponse
from django.views import View

from ..mixins import SuperuserRequiredMixin
from ..utils import get_log_path


class LogRefreshFileView(SuperuserRequiredMixin, View):
	"""Vacía un fichero de log."""

	def get(self, request, file_name):
		with open(get_log_path(file_name), 'w'):
			pass

		return JsonResponse({'delete': True})
