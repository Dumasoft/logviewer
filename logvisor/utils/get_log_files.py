import os
from fnmatch import fnmatch

from django.http import Http404

from ..settings import setting


def get_log_files():
	"""Nombres de los ficheros de log de la carpeta, ordenados."""
	folder = setting('LOGVISOR_FILES_DIR')
	pattern = setting('LOGVISOR_FILES_PATTERN')
	if not os.path.isdir(folder):
		return []

	return sorted(
		name for name in os.listdir(folder)
		if fnmatch(name, pattern) and os.path.isfile(os.path.join(folder, name))
	)


def get_log_path(file_name):
	"""Ruta de un fichero de log; solo se aceptan los que lista get_log_files, así que no se sale de la carpeta."""
	if file_name not in get_log_files():
		raise Http404

	return os.path.join(setting('LOGVISOR_FILES_DIR'), file_name)
