from django.urls import path, re_path

from .views import LogDownloadView, LogJsonView, LogRefreshFileView, LogViewerView

urlpatterns = [
	path('', LogViewerView.as_view(), name='log_file_view'),
	re_path(r'^json/(?P<file_name>[\w.-]*)$', LogJsonView.as_view(), name='log_json_view'),
	re_path(r'^delete/(?P<file_name>[\w.-]+)$', LogRefreshFileView.as_view(), name='refresh_file_log'),
	re_path(r'^download/single-file/(?P<file_name>[\w.-]+)$', LogDownloadView.as_view(), name='log_download_file_view'),
	path('download.zip/', LogDownloadView.as_view(), name='log_download_zip_view'),
]
