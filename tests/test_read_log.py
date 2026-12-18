import os
import tempfile

from django.test import SimpleTestCase, override_settings

from logvisor.utils import read_log
from logvisor.utils.read_log import tail


class ReadLogTests(SimpleTestCase):

	def setUp(self):
		self.folder = tempfile.TemporaryDirectory()
		self.path = os.path.join(self.folder.name, 'app.log')

	def tearDown(self):
		self.folder.cleanup()

	def write(self, text, mode='w'):
		with open(self.path, mode, encoding='utf8') as file:
			file.write(text)

	def test_entries_newest_first(self):
		self.write(
			'INFO 2026-12-18 10:00:00,000 Server started\n'
			'WARNING 2026-12-18 10:00:01,500 Slow query\n'
		)
		entries, truncated = read_log(self.path)
		self.assertEqual(entries, [
			{'level': 'WARNING', 'date': '2026-12-18 10:00:01,500', 'message': 'Slow query'},
			{'level': 'INFO', 'date': '2026-12-18 10:00:00,000', 'message': 'Server started'},
		])
		self.assertFalse(truncated)

	def test_traceback_belongs_to_previous_entry(self):
		self.write(
			'ERROR 2026-12-18 10:00:00,000 Internal Server Error: /\n'
			'Traceback (most recent call last):\n'
			'  File "views.py", line 1\n'
			'ZeroDivisionError: division by zero\n'
			'INFO 2026-12-18 10:00:01,000 Next\n'
		)
		entries, _ = read_log(self.path)
		self.assertEqual(entries[1]['message'], 'Internal Server Error: /\nTraceback (most recent call last):\n'
												'  File "views.py", line 1\nZeroDivisionError: division by zero')

	def test_other_formats(self):
		self.write(
			'[ERROR] [2026-12-18 10:00:00] Square brackets\n'
			'2026-12-18 10:00:01,000 DEBUG Date first\n'
			'2026-12-18T10:00:02.123 CRITICAL ISO date\n'
		)
		entries, _ = read_log(self.path)
		self.assertEqual([entry['level'] for entry in entries], ['CRITICAL', 'DEBUG', 'ERROR'])
		self.assertEqual(entries[0]['date'], '2026-12-18T10:00:02.123')

	def test_lines_without_header_at_the_start_are_ignored(self):
		self.write('  orphan line\nINFO 2026-12-18 10:00:00,000 First\n')
		entries, _ = read_log(self.path)
		self.assertEqual(len(entries), 1)

	@override_settings(LOGVISOR_ENTRY_PATTERNS=r'^(?P<date>\S+) (?P<level>\w+) (?P<message>.*)$')
	def test_custom_pattern(self):
		self.write('12:00 warn Disk almost full\n')
		entries, _ = read_log(self.path)
		self.assertEqual(entries, [{'level': 'WARN', 'date': '12:00', 'message': 'Disk almost full'}])

	@override_settings(LOGVISOR_MAX_READ_LINES=3)
	def test_only_last_lines(self):
		self.write(''.join(f'INFO 2026-12-18 10:00:00,000 Line {number}\n' for number in range(10)))
		entries, truncated = read_log(self.path)
		self.assertEqual([entry['message'] for entry in entries], ['Line 9', 'Line 8', 'Line 7'])
		self.assertTrue(truncated)

	def test_invalid_utf8_is_replaced(self):
		with open(self.path, 'wb') as file:
			file.write(b'INFO 2026-12-18 10:00:00,000 caf\xe9\n')
		entries, _ = read_log(self.path)
		self.assertEqual(entries[0]['message'], 'caf�')


class TailTests(SimpleTestCase):

	def setUp(self):
		self.folder = tempfile.TemporaryDirectory()
		self.path = os.path.join(self.folder.name, 'big.log')

	def tearDown(self):
		self.folder.cleanup()

	def test_tail_reads_across_blocks(self):
		lines = [f'line {number} ' + 'x' * 200 for number in range(5000)]
		with open(self.path, 'w', encoding='utf8') as file:
			file.write('\n'.join(lines) + '\n')

		for count in (1, 10, 400, 4999, 5000, 6000):
			result, truncated = tail(self.path, count)
			self.assertEqual(result, lines[-count:])
			self.assertEqual(truncated, count < 5000)

	def test_tail_without_final_newline_and_crlf(self):
		with open(self.path, 'wb') as file:
			file.write(b'a\r\nb\r\nc')
		self.assertEqual(tail(self.path, 2), (['b', 'c'], True))
		self.assertEqual(tail(self.path, 3), (['a', 'b', 'c'], False))

	def test_empty_file(self):
		open(self.path, 'w').close()
		self.assertEqual(tail(self.path, 10), ([], False))

	def test_multibyte_characters_on_block_boundaries(self):
		lines = ['ñandú ☃ ' * 3000 for _ in range(30)]
		with open(self.path, 'w', encoding='utf8') as file:
			file.write('\n'.join(lines) + '\n')
		self.assertEqual(tail(self.path, 25)[0], lines[-25:])
