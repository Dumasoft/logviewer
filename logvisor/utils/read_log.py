import os
import re
from functools import lru_cache

from ..settings import setting

BLOCK_SIZE = 64 * 1024


@lru_cache(maxsize=8)
def compile_patterns(patterns):
	return [re.compile(pattern) for pattern in patterns]


def entry_patterns():
	"""Expresiones de LOGVISOR_ENTRY_PATTERNS, que puede ser una sola o una lista."""
	patterns = setting('LOGVISOR_ENTRY_PATTERNS')
	if isinstance(patterns, (str, re.Pattern)):
		patterns = [patterns]

	return compile_patterns(tuple(pattern if isinstance(pattern, str) else pattern.pattern for pattern in patterns))


def tail(path, count):
	"""Últimas `count` líneas del fichero y si había más. Lee desde el final, por bloques, así que un log de varios
	gigas se abre igual de rápido que uno pequeño."""
	with open(path, 'rb') as file:
		position = file.seek(0, os.SEEK_END)
		data = b''
		newlines = 0
		# Hace falta un salto más que líneas: lo que queda antes del primero puede ser una línea a medias.
		while position > 0 and newlines <= count:
			step = min(BLOCK_SIZE, position)
			position -= step
			file.seek(position)
			block = file.read(step)
			newlines += block.count(b'\n')
			data = block + data

	lines = data.decode('utf8', errors='replace').split('\n')
	if lines and lines[-1] == '':
		lines.pop()

	truncated = position > 0 or len(lines) > count
	return [line.rstrip('\r') for line in lines[-count:]], truncated


def match_entry(line, patterns):
	for pattern in patterns:
		match = pattern.match(line)
		if match:
			entry = match.groupdict()
			return {'level': entry.get('level', '').upper(), 'date': entry.get('date', ''),
					'message': entry.get('message', '')}

	return None


def read_log(path):
	"""Entradas de las últimas líneas del log, de la más reciente a la más antigua, y si el log tiene más líneas."""
	lines, truncated = tail(path, setting('LOGVISOR_MAX_READ_LINES'))
	patterns = entry_patterns()

	entries = []
	for line in lines:
		entry = match_entry(line, patterns)
		if entry:
			entries.append(entry)
		elif entries:
			# Las líneas sin cabecera (trazas de error) son parte de la entrada anterior.
			entries[-1]['message'] += '\n' + line

	entries.reverse()
	return entries, truncated
