from django.views.generic import TemplateView

from .. import __version__
from ..mixins import SuperuserRequiredMixin
from ..settings import LOG_VIEWER_FILE_LIST_TITLE, LOG_VIEWER_PAGE_LENGTH


class LogViewerView(SuperuserRequiredMixin, TemplateView):
	"""Página del visor; los ficheros y sus entradas los pide el JS a LogJsonView."""
	template_name = 'logviewer/log_viewer.html'

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context['custom_file_list_title'] = LOG_VIEWER_FILE_LIST_TITLE
		context['page_length'] = LOG_VIEWER_PAGE_LENGTH
		context['has_permission'] = True
		context['version'] = __version__
		return context
