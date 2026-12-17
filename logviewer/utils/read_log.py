import re
from collections import deque

from ..settings import LOG_VIEWER_MAX_READ_LINES

# Formato «NIVEL fecha mensaje» del formateador de los proyectos: '{levelname} {asctime} ... {message}'.
ENTRY = re.compile(
	r'^\[?(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\]? '
	r'(?P<date>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) (?P<message>.*)$'
)


def read_log(path):
	"""Entradas de las últimas líneas del log, de la más reciente a la más antigua."""
	with open(path, encoding='utf8', errors='replace') as file:
		lines = deque(file, maxlen=LOG_VIEWER_MAX_READ_LINES)

	entries = []
	for line in lines:
		match = ENTRY.match(line)
		if match:
			entries.append(match.groupdict())
		elif entries:
			# Las líneas sin cabecera (trazas de error) son parte de la entrada anterior.
			entries[-1]['message'] += '\n' + line.rstrip('\n')

	entries.reverse()
	return entries
