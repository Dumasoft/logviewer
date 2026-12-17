import os
from fnmatch import fnmatch

from django.http import Http404

from ..settings import LOG_VIEWER_FILES_DIR, LOG_VIEWER_FILES_PATTERN


def get_log_files():
	"""Nombres de los ficheros de log de la carpeta, ordenados."""
	if not os.path.isdir(LOG_VIEWER_FILES_DIR):
		return []

	return sorted(
		name for name in os.listdir(LOG_VIEWER_FILES_DIR)
		if fnmatch(name, LOG_VIEWER_FILES_PATTERN) and os.path.isfile(os.path.join(LOG_VIEWER_FILES_DIR, name))
	)


def get_log_path(file_name):
	"""Ruta de un fichero de log; solo se aceptan los que lista get_log_files."""
	if file_name not in get_log_files():
		raise Http404

	return os.path.join(LOG_VIEWER_FILES_DIR, file_name)
