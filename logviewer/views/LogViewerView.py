from django.utils.module_loading import import_string
from django.views.generic import TemplateView

from .. import __version__
from ..mixins import SuperuserRequiredMixin
from ..settings import LOG_VIEWER_ADMIN_SITE, LOG_VIEWER_FILE_LIST_TITLE, LOG_VIEWER_PAGE_LENGTH


class LogViewerView(SuperuserRequiredMixin, TemplateView):
	"""Página del visor, dentro del admin; los ficheros y sus entradas los pide el JS a LogJsonView."""
	template_name = 'logviewer/log_viewer.html'

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context.update(import_string(LOG_VIEWER_ADMIN_SITE).each_context(self.request))
		context['title'] = LOG_VIEWER_FILE_LIST_TITLE
		context['page_length'] = LOG_VIEWER_PAGE_LENGTH
		context['version'] = __version__
		return context
