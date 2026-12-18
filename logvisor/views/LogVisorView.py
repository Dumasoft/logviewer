from django.utils.module_loading import import_string
from django.utils.translation import pgettext
from django.views.generic import TemplateView

from .. import __version__
from ..mixins import SuperuserRequiredMixin
from ..settings import setting


class LogVisorView(SuperuserRequiredMixin, TemplateView):
	"""Página del visor, dentro del admin; los ficheros y sus entradas los pide el JS a LogJsonView."""
	template_name = 'logvisor/logvisor.html'

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context.update(import_string(setting('LOGVISOR_ADMIN_SITE')).each_context(self.request))
		context['title'] = setting('LOGVISOR_FILE_LIST_TITLE')
		context['page_length'] = setting('LOGVISOR_PAGE_LENGTH')
		context['max_lines'] = setting('LOGVISOR_MAX_READ_LINES')
		context['files_dir'] = str(setting('LOGVISOR_FILES_DIR'))
		context['version'] = __version__
		context['strings'] = self.strings()
		return context

	@staticmethod
	def strings():
		"""Textos del JS, ya traducidos. {file} y {count} se sustituyen allí."""
		return {
			'no_files': pgettext('logvisor', 'There are no log files in {dir}.'),
			'files_error': pgettext('logvisor', 'Could not load the list of logs.'),
			'file_error': pgettext('logvisor', 'Could not load {file}.'),
			'no_matches': pgettext('logvisor', 'No entries match the filters.'),
			'empty': pgettext('logvisor', 'This log is empty.'),
			'unparsed': pgettext('logvisor', 'No line of this log matches the expected format. Check LOGVISOR_ENTRY_PATTERNS.'),
			'entry': pgettext('logvisor', '{count} entry'),
			'entries': pgettext('logvisor', '{count} entries'),
			'truncated': pgettext('logvisor', 'Only the last {count} lines are shown.'),
			'confirm_empty': pgettext('logvisor', 'Empty {file}? This cannot be undone.'),
			'empty_error': pgettext('logvisor', 'Could not empty {file}.'),
			'first_page': pgettext('logvisor', 'First page'),
			'previous_page': pgettext('logvisor', 'Previous page'),
			'next_page': pgettext('logvisor', 'Next page'),
			'last_page': pgettext('logvisor', 'Last page'),
		}
