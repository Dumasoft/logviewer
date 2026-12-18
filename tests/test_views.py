import io
import os
import shutil
import tempfile
import zipfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation


class ViewTests(TestCase):

	@classmethod
	def setUpTestData(cls):
		cls.superuser = User.objects.create_superuser('admin', 'admin@example.com', 'password')
		cls.staff = User.objects.create_user('staff', 'staff@example.com', 'password', is_staff=True)

	def setUp(self):
		self.folder = tempfile.mkdtemp()
		self.addCleanup(shutil.rmtree, self.folder)
		override = override_settings(LOGVISOR_FILES_DIR=self.folder)
		override.enable()
		self.addCleanup(override.disable)

		self.write('app.log', 'ERROR 2026-12-18 10:00:00,000 Boom\nINFO 2026-12-18 10:00:01,000 Fine\n')
		self.write('app.log.1', 'INFO 2026-12-17 10:00:00,000 Old\n')
		self.write('notes.txt', 'Not a log')

	def write(self, name, text):
		with open(os.path.join(self.folder, name), 'w', encoding='utf8') as file:
			file.write(text)

	def test_anonymous_is_sent_to_login(self):
		for url in (reverse('log_file_view'), reverse('log_json_view', args=['app.log'])):
			response = self.client.get(url)
			self.assertEqual(response.status_code, 302)
			self.assertIn('login', response['Location'])

	def test_staff_without_superuser_is_forbidden(self):
		self.client.force_login(self.staff)
		self.assertEqual(self.client.get(reverse('log_file_view')).status_code, 403)
		self.assertEqual(self.client.get(reverse('log_download_zip_view')).status_code, 403)

	def test_viewer_page(self):
		self.client.force_login(self.superuser)
		response = self.client.get(reverse('log_file_view'))
		self.assertContains(response, 'System logs')
		self.assertContains(response, 'logvisor/js/logvisor.js?v=')
		self.assertContains(response, 'id="logvisor-strings"')

	def test_viewer_page_in_spanish(self):
		self.client.force_login(self.superuser)
		with translation.override('es'):
			response = self.client.get(reverse('log_file_view'), headers={'Accept-Language': 'es'})
		self.assertContains(response, 'Logs del sistema')
		self.assertContains(response, 'Vaciar')

	def test_json_lists_only_matching_files(self):
		self.client.force_login(self.superuser)
		data = self.client.get(reverse('log_json_view', args=[''])).json()
		self.assertEqual([item['name_file'] for item in data['log_files']], ['app.log', 'app.log.1'])
		self.assertNotIn('logs', data)

	def test_json_with_entries(self):
		self.client.force_login(self.superuser)
		data = self.client.get(reverse('log_json_view', args=['app.log'])).json()
		self.assertEqual([entry['level'] for entry in data['logs']], ['INFO', 'ERROR'])
		self.assertFalse(data['truncated'])

	def test_unknown_or_outside_files_are_404(self):
		self.client.force_login(self.superuser)
		for name in ('missing.log', 'notes.txt', '..'):
			self.assertEqual(self.client.get(reverse('log_json_view', args=[name])).status_code, 404)
			self.assertEqual(self.client.get(f'/logs/download/single-file/{name}').status_code, 404)

	def test_download_one_file(self):
		self.client.force_login(self.superuser)
		response = self.client.get(reverse('log_download_file_view', args=['app.log']))
		self.assertEqual(response['Content-Disposition'], 'attachment; filename="app.log"')
		self.assertIn(b'Boom', b''.join(response.streaming_content))

	def test_download_zip(self):
		self.client.force_login(self.superuser)
		response = self.client.get(reverse('log_download_zip_view'))
		archive = zipfile.ZipFile(io.BytesIO(b''.join(response.streaming_content)))
		self.assertEqual(sorted(archive.namelist()), ['app.log', 'app.log.1'])

	def test_empty_file_needs_post(self):
		self.client.force_login(self.superuser)
		url = reverse('refresh_file_log', args=['app.log'])
		self.assertEqual(self.client.get(url).status_code, 405)
		self.assertEqual(self.client.post(url).status_code, 204)
		self.assertEqual(os.path.getsize(os.path.join(self.folder, 'app.log')), 0)

	def test_empty_file_checks_csrf(self):
		client = self.client_class(enforce_csrf_checks=True)
		client.force_login(self.superuser)
		self.assertEqual(client.post(reverse('refresh_file_log', args=['app.log'])).status_code, 403)

	def test_missing_folder(self):
		self.client.force_login(self.superuser)
		with override_settings(LOGVISOR_FILES_DIR=os.path.join(self.folder, 'missing')):
			data = self.client.get(reverse('log_json_view', args=[''])).json()
		self.assertEqual(data['log_files'], [])
