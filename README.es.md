# Logvisor

[English](https://github.com/Dumasoft/logvisor/blob/main/README.md) · **Español**

Visor de logs para el admin de Django. Lee los ficheros de log que escribe tu proyecto y los muestra dentro del admin,
donde puedes buscar en ellos, filtrarlos por nivel, desplegar las trazas de error, seguirlos en directo y descargarlos.
No tiene más dependencias que Django.

![El visor en el admin de Django, con una traza de error desplegada](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor.es.png)

## ¿En qué destaca?

- **Nativo en el admin.** Es una página más del admin, con su menú lateral, sus migas de pan y sus colores. Sigue los
  temas claro y oscuro del admin y funciona con sitios de admin propios.
- **Rápido con logs enormes.** Lee el fichero desde el final, por bloques, y solo las líneas que necesita. Un log de
  varios gigas se abre igual de rápido que uno pequeño.
- **Trazas de error completas.** Las líneas que no empiezan una entrada nueva son parte de la anterior, así que una traza
  es una sola entrada. Se muestra plegada y solo se ve su primera línea.
- **Seguro por defecto.** Solo lo ven los superusuarios. Solo abre ficheros de la carpeta que indiques y que cumplan el
  patrón, así que una URL manipulada no puede leer nada más. Vaciar un log necesita un POST con token CSRF, y el
  contenido de los logs se muestra siempre como texto, nunca como HTML.
- **Sin dependencias.** Ni jQuery, ni tipografías de iconos, ni nada cargado desde un CDN.
- **Enlaces que puedes compartir.** El fichero, el nivel, la búsqueda y la página van en la URL. Si recargas o envías el
  enlace, ves las mismas entradas.

![Búsqueda de «timeout» entre los errores: las coincidencias se resaltan, también dentro de las trazas](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor-search.es.png)

## ¿Qué incluye?

- Lista de ficheros de log con su tamaño y fecha de modificación, incluidos los rotados (`app.log.1`…).
- Búsqueda en la fecha y el mensaje, con las coincidencias resaltadas. Las trazas que contienen lo buscado se abren
  solas.
- Filtros por nivel (Critical, Error, Warning, Info y Debug) con el número de entradas de cada uno.
- Modo en directo: el log se recarga cada 5 segundos y se pausa mientras la pestaña está oculta.
- Descarga de un log o de todos en un zip.
- Vaciado de un log, tras confirmarlo.
- Paginación, con las entradas más recientes primero.
- Textos en inglés y castellano, según el idioma activo de Django.
- Diseño que se adapta a pantallas estrechas.

![El visor con el admin en modo oscuro](https://raw.githubusercontent.com/Dumasoft/logvisor/main/docs/images/logvisor-dark.es.png)

## Requisitos

- Python 3.10 o superior.
- Django 4.2 o superior, con `django.contrib.admin` activado.

## Instalación

```bash
pip install logvisor
```

Añade la app a `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    ...
    'django.contrib.admin',
    'logvisor',
]
```

Añade sus URLs al `urls.py` de tu proyecto. Si las pones dentro de `admin/`, tienen que ir **antes** que
`admin.site.urls`, porque el admin responde a todas las URLs que empiezan por su prefijo:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/logs/', include('logvisor.urls')),
    path('admin/', admin.site.urls),
]
```

Después abre `/admin/logs/` con un superusuario.

## Cómo escribir los logs

Por defecto, el visor busca los ficheros en el ajuste `LOGS_DIR` o, si no existe, en `BASE_DIR / 'logs'`. Reconoce cada
entrada por su nivel y su fecha, en cualquier orden:

```text
ERROR 2026-12-18 10:01:09,057 payments Payment gateway timeout for order #10820
2026-12-18 10:01:09,057 ERROR payments Payment gateway timeout for order #10820
[ERROR] [2026-12-18T10:01:09.057] payments Payment gateway timeout for order #10820
```

Una configuración de `LOGGING` que escribe ficheros que el visor entiende y los rota al llegar a 5 MB:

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

## Ajustes

Todos son opcionales.

| Ajuste                       | Para qué sirve                                                                | Valor por defecto                          |
|------------------------------|-------------------------------------------------------------------------------|--------------------------------------------|
| `LOGVISOR_FILES_DIR`         | Carpeta de los logs                                                           | `LOGS_DIR` o, si no, `BASE_DIR / 'logs'`   |
| `LOGVISOR_FILES_PATTERN`     | Qué ficheros de esa carpeta se listan (patrón de `fnmatch`)                   | `'*.log*'`                                 |
| `LOGVISOR_MAX_READ_LINES`    | Cuántas líneas se leen del final de cada fichero                              | `1000`                                     |
| `LOGVISOR_PAGE_LENGTH`       | Entradas por página                                                           | `100`                                      |
| `LOGVISOR_FILE_LIST_TITLE`   | Título de la página                                                           | `'System logs'`, traducido                 |
| `LOGVISOR_ENTRY_PATTERNS`    | Expresión regular, o lista de ellas, que reconoce el comienzo de una entrada  | Nivel y fecha, en cualquier orden          |
| `LOGVISOR_ADMIN_SITE`        | Sitio de admin cuyo menú y cabecera muestra la página                         | `'django.contrib.admin.site'`              |

### Otros formatos de log

Si tus logs usan otro formato, define `LOGVISOR_ENTRY_PATTERNS` con una o varias expresiones regulares. Cada una debe
tener los grupos con nombre `level`, `date` y `message`, y se usa la primera que encaje con la línea:

```python
# 18/12/2026 10:01:09 [error] Payment gateway timeout
LOGVISOR_ENTRY_PATTERNS = [
    r'^(?P<date>\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}) \[(?P<level>\w+)\] (?P<message>.*)$',
]
```

Los niveles se muestran en mayúsculas. Los filtros por nivel cubren `CRITICAL`, `ERROR`, `WARNING`, `INFO` y `DEBUG`;
las entradas con cualquier otro nivel aparecen en «Todos».

### Sitio de admin propio

Si tu proyecto usa su propio `AdminSite`, indícalo para que la página muestre su menú y su cabecera:

```python
LOGVISOR_ADMIN_SITE = 'miproyecto.admin.custom_admin_site'
```

### Aspecto

El visor toma sus colores de las variables CSS del admin (`--primary`, `--body-fg`, `--hairline-color`…), así que sigue
el tema del admin y cualquier cambio que hagas en esas variables. Los colores de los niveles tienen sus propias
variables:

```css
.logvisor {
    --logvisor-critical: #B0246E;
    --logvisor-error: #D33A2C;
    --logvisor-warning: #C98500;
    --logvisor-info: #23905A;
    --logvisor-debug: #5A7896;
}
```

Para cambiar la propia página, copia `logvisor/templates/logvisor/logvisor.html` en la carpeta `templates` de tu
proyecto con la misma ruta.

## URLs

| Nombre                   | URL                                 | Qué hace                                               |
|--------------------------|-------------------------------------|--------------------------------------------------------|
| `log_file_view`          | `''`                                | La página del visor                                    |
| `log_json_view`          | `json/` y `json/<fichero>`          | Lista de ficheros en JSON y, con un fichero, sus entradas |
| `log_download_file_view` | `download/single-file/<fichero>`    | Descarga un log                                        |
| `log_download_zip_view`  | `download.zip/`                     | Descarga todos los logs en un zip                      |
| `refresh_file_log`       | `delete/<fichero>` (POST)           | Vacía un log                                           |

Todas piden un superusuario: a los visitantes anónimos se les lleva al inicio de sesión y el resto de usuarios recibe
un 403.

## Desarrollo

La versión se indica en un único sitio: `logvisor/__init__.py`.

Tests, con Django instalado:

```bash
python -m django test --settings=tests.settings
```

## Licencia

BSD 2-Clause. Consulta [LICENSE](https://github.com/Dumasoft/logvisor/blob/main/LICENSE).
