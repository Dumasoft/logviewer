import os

from django.conf import settings
from django.utils.translation import pgettext_lazy

# Formato «NIVEL fecha mensaje» del formateador '{levelname} {asctime} {message}', y también «fecha NIVEL mensaje».
LEVEL = r'\[?(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\]?'
DATE = r'\[?(?P<date>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?)\]?'
ENTRY_PATTERNS = [
	rf'^{LEVEL}\s+{DATE}\s+(?P<message>.*)$',
	rf'^{DATE}\s+{LEVEL}\s+(?P<message>.*)$',
]


def default_files_dir():
	"""La carpeta donde el proyecto escribe sus logs (LOGS_DIR) o BASE_DIR/logs."""
	return getattr(settings, 'LOGS_DIR', None) or os.path.join(settings.BASE_DIR, 'logs')


DEFAULTS = {
	'LOGVISOR_FILES_DIR': default_files_dir,
	'LOGVISOR_FILES_PATTERN': '*.log*',
	'LOGVISOR_PAGE_LENGTH': 100,
	'LOGVISOR_MAX_READ_LINES': 1000,
	'LOGVISOR_FILE_LIST_TITLE': pgettext_lazy('logvisor', 'System logs'),
	'LOGVISOR_ENTRY_PATTERNS': ENTRY_PATTERNS,
	# Sitio de admin cuyo contexto (menú lateral, cabecera) recibe la página del visor.
	'LOGVISOR_ADMIN_SITE': 'django.contrib.admin.site',
}


def setting(name):
	"""Valor de un ajuste del visor; se lee en cada llamada para que override_settings funcione."""
	if hasattr(settings, name):
		return getattr(settings, name)

	default = DEFAULTS[name]
	return default() if callable(default) else default
