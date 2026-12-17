from django.http import JsonResponse
from django.views import View

from ..mixins import SuperuserRequiredMixin
from ..utils import get_log_files, get_log_path, read_log


class LogJsonView(SuperuserRequiredMixin, View):
	"""Lista de ficheros de log y, si se pide uno, sus entradas."""

	def get(self, request, file_name=''):
		data = {'log_files': [{'name_file': name} for name in get_log_files()]}

		if file_name:
			data['logs'] = read_log(get_log_path(file_name))

		return JsonResponse(data)
