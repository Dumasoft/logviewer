import os

from django.http import JsonResponse
from django.views import View

from ..mixins import SuperuserRequiredMixin
from ..utils import get_log_files, get_log_path, read_log


class LogJsonView(SuperuserRequiredMixin, View):
	"""Lista de ficheros de log, con su tamaño y fecha, y, si se pide uno, sus entradas."""

	def get(self, request, file_name=''):
		data = {'log_files': [self.file_info(name) for name in get_log_files()]}

		if file_name:
			data['logs'], data['truncated'] = read_log(get_log_path(file_name))

		return JsonResponse(data)

	@staticmethod
	def file_info(name):
		stat = os.stat(get_log_path(name))
		return {'name_file': name, 'size': stat.st_size, 'modified': stat.st_mtime}
