# Logvisor

**English** · [Español](https://github.com/Dumasoft/logvisor/blob/main/README.es.md)

A log viewer for the Django admin. It reads the log files your project writes and shows them inside the admin, where
you can search them, filter them by level, unfold tracebacks, follow them live and download them. It has no
dependencies besides Django.

![The viewer in the Django admin, with a traceback unfolded](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor.png)

## What sets it apart?

- **Native in the admin.** It's a page of the admin itself, with its side menu, breadcrumbs and colors. It follows the
  admin's light and dark themes and works with custom admin sites.
- **Fast with huge logs.** It reads the file from the end, in blocks, and only the lines it needs. A log of several
  gigabytes opens as fast as a small one.
- **Tracebacks in one piece.** Lines that don't start a new entry belong to the previous one, so a traceback is a single
  entry. It shows folded, with only its first line visible.
- **Safe by default.** Only superusers can see it. It only opens files from the folder you set that match the pattern,
  so a crafted URL can't read anything else. Emptying a log takes a POST with a CSRF token, and log content is always
  shown as text, never as HTML.
- **No dependencies.** No jQuery, no icon fonts and nothing loaded from a CDN.
- **Links you can share.** The file, level, search and page go in the URL. If you reload or send the link, you see the
  same entries.

![Searching "timeout" among the errors: matches are highlighted, inside tracebacks too](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor-search.png)

## What's included?

- A list of log files with their size and last modification date, rotated files (`app.log.1`…) included.
- Search through the date and message, with the matches highlighted. Tracebacks that contain the search open by
  themselves.
- Level filters (Critical, Error, Warning, Info and Debug) with the number of entries of each.
- Live mode: the log reloads every 5 seconds and pauses while the tab is hidden.
- Download one log, or all of them in a zip.
- Empty a log, after confirming.
- Pagination, newest entries first.
- English and Spanish interface, following Django's active language.
- A layout that adapts to narrow screens.

![The viewer with the admin in dark mode](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor-dark.png)

## Requirements

- Python 3.10 or later.
- Django 4.2 or later, with `django.contrib.admin` enabled.

## Installation

```bash
pip install logvisor
```

Add the app to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    ...
    'django.contrib.admin',
    'logvisor',
]
```

Add its URLs to your project's `urls.py`. If you put them under `admin/`, they must go **before** `admin.site.urls`,
because the admin answers every URL that starts with its prefix:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/logs/', include('logvisor.urls')),
    path('admin/', admin.site.urls),
]
```

Then open `/admin/logs/` while signed in as a superuser.

## Writing the logs

By default, the viewer looks for the files in the `LOGS_DIR` setting or, if there isn't one, in `BASE_DIR / 'logs'`.
It recognizes each entry by its level and date, in either order:

```text
ERROR 2026-12-18 10:01:09,057 payments Payment gateway timeout for order #10820
2026-12-18 10:01:09,057 ERROR payments Payment gateway timeout for order #10820
[ERROR] [2026-12-18T10:01:09.057] payments Payment gateway timeout for order #10820
```

A `LOGGING` setup that writes files the viewer understands, rotating them at 5 MB:

```python
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'app.log',
            'maxBytes': 5 * 1024 * 1024,
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}
```

## Settings

All of them are optional.

| Setting                      | What it does                                                               | Default                                  |
|------------------------------|----------------------------------------------------------------------------|------------------------------------------|
| `LOGVISOR_FILES_DIR`         | Folder with the logs                                                       | `LOGS_DIR`, or else `BASE_DIR / 'logs'`  |
| `LOGVISOR_FILES_PATTERN`     | Which files of that folder are listed (`fnmatch` pattern)                  | `'*.log*'`                               |
| `LOGVISOR_MAX_READ_LINES`    | How many lines are read from the end of each file                          | `1000`                                   |
| `LOGVISOR_PAGE_LENGTH`       | Entries per page                                                           | `100`                                    |
| `LOGVISOR_FILE_LIST_TITLE`   | Page title                                                                 | `'System logs'`, translated              |
| `LOGVISOR_ENTRY_PATTERNS`    | Regular expression, or list of them, that recognizes the start of an entry | Level and date, in either order          |
| `LOGVISOR_ADMIN_SITE`        | Admin site whose menu and header the page shows                            | `'django.contrib.admin.site'`            |

### Other log formats

If your logs use another format, set `LOGVISOR_ENTRY_PATTERNS` with one or more regular expressions. Each one must
have the named groups `level`, `date` and `message`, and the first one that matches a line wins:

```python
# 18/12/2026 10:01:09 [error] Payment gateway timeout
LOGVISOR_ENTRY_PATTERNS = [
    r'^(?P<date>\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}) \[(?P<level>\w+)\] (?P<message>.*)$',
]
```

Levels are shown in uppercase. The level filters cover `CRITICAL`, `ERROR`, `WARNING`, `INFO` and `DEBUG`; entries
with any other level appear under "All".

### Custom admin site

If your project uses its own `AdminSite`, point to it so the page shows its menu and header:

```python
LOGVISOR_ADMIN_SITE = 'myproject.admin.custom_admin_site'
```

### Look

The viewer takes its colors from the admin's CSS variables (`--primary`, `--body-fg`, `--hairline-color`…), so it
follows the admin's theme and any change you make to those variables. The level colors have their own variables:

```css
.logvisor {
    --logvisor-critical: #B0246E;
    --logvisor-error: #D33A2C;
    --logvisor-warning: #C98500;
    --logvisor-info: #23905A;
    --logvisor-debug: #5A7896;
}
```

To change the page itself, copy `logvisor/templates/logvisor/logvisor.html` into your project's `templates` folder
with the same path.

## URLs

| Name                     | URL                                 | What it does                                   |
|--------------------------|-------------------------------------|------------------------------------------------|
| `log_file_view`          | `''`                                | The viewer page                                |
| `log_json_view`          | `json/` and `json/<file>`           | File list in JSON and, with a file, its entries |
| `log_download_file_view` | `download/single-file/<file>`       | Downloads one log                              |
| `log_download_zip_view`  | `download.zip/`                     | Downloads every log in a zip                   |
| `refresh_file_log`       | `delete/<file>` (POST)              | Empties a log                                  |

All of them require a superuser: anonymous visitors are sent to the login page and other users get a 403.

## Development

The version is set in one place only: `logvisor/__init__.py`.

Tests, with Django installed:

```bash
python -m django test --settings=tests.settings
```

## License

BSD 2-Clause. See [LICENSE](https://github.com/Dumasoft/logvisor/blob/main/LICENSE).
