import zipfile
from io import BytesIO

from django.http import FileResponse
from django.utils.timezone import now
from django.views import View

from ..mixins import SuperuserRequiredMixin
from ..utils import get_log_files, get_log_path


class LogDownloadView(SuperuserRequiredMixin, View):
	"""Descarga un fichero de log o, sin nombre, todos en un zip."""

	def get(self, request, file_name=''):
		if file_name:
			return FileResponse(open(get_log_path(file_name), 'rb'), as_attachment=True, filename=file_name,
								content_type='text/plain; charset=utf-8')

		buffer = BytesIO()
		with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
			for name in get_log_files():
				zip_file.write(get_log_path(name), arcname=name)

		buffer.seek(0)
		return FileResponse(buffer, as_attachment=True, filename=f'log_{now():%Y%m%dT%H%M%S}.zip')
