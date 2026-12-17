import os

from django.conf import settings

# Por defecto, la carpeta donde el proyecto escribe sus logs (LOGS_DIR) o BASE_DIR/logs.
LOG_VIEWER_FILES_DIR = getattr(settings, 'LOG_VIEWER_FILES_DIR',
							   getattr(settings, 'LOGS_DIR', os.path.join(settings.BASE_DIR, 'logs')))
LOG_VIEWER_FILES_PATTERN = getattr(settings, 'LOG_VIEWER_FILES_PATTERN', '*.log*')
LOG_VIEWER_PAGE_LENGTH = getattr(settings, 'LOG_VIEWER_PAGE_LENGTH', 100)
LOG_VIEWER_MAX_READ_LINES = getattr(settings, 'LOG_VIEWER_MAX_READ_LINES', 1000)
LOG_VIEWER_FILE_LIST_TITLE = getattr(settings, 'LOG_VIEWER_FILE_LIST_TITLE', 'Logs de sistema')
# Sitio de admin cuyo contexto (menú lateral, cabecera) recibe la página del visor.
LOG_VIEWER_ADMIN_SITE = getattr(settings, 'LOG_VIEWER_ADMIN_SITE', 'django.contrib.admin.site')
