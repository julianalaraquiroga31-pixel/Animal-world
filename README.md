# Animal World — REDA
Prototipo académico para grado cuarto de la Institución Educativa Jorge Eliécer Gaitán, Maripí, Boyacá. No implica aprobación institucional. Catálogo inicial: tres guías PDF y tres juegos de tarjetas HTML originales; cuestionario en la página principal. Los recursos de terceros no están incorporados hasta verificar permisos.

## Ejecutar localmente (Windows)
1. Descomprime el ZIP y abre esta carpeta en Visual Studio Code.
2. Abre la terminal PowerShell. Necesitas Python 3.10 o superior.
3. Ejecuta `$env:ADMIN_TOKEN = "elige-un-token-largo-y-secreto"` (opcional, habilita moderación).
4. Ejecuta `python app.py` y visita http://localhost:8000. No abras index.html directamente: requiere la API Python.

## GitHub y Render
1. Crea un repositorio nuevo en GitHub. Sube **el contenido de esta carpeta**, incluyendo `app.py`, `index.html`, `render.yaml`, `requirements.txt`, `static`, `recursos`, `documentacion` y `recursos.json`. No subas la base de datos ni tokens.
2. En Render conecta GitHub y selecciona New > Blueprint para usar `render.yaml`. Alternativamente crea un Web Service de Python, Build Command `pip install -r requirements.txt`, Start Command `gunicorn app:application --bind 0.0.0.0:$PORT`. Configura `ADMIN_TOKEN` como secreto largo, y Health Check Path `/api/health`.
3. Espera el despliegue y abre la URL asignada. Consulta el token en las variables del servicio y úsalo únicamente en el panel de gestión docente.
4. Prueba catálogo, descarga y envío de un aporte de ejemplo. Apruébalo únicamente después de verificar autoría, enlace, licencia y pertinencia pedagógica.

**Persistencia:** el disco de un servicio gratuito de Render es efímero. Los aportes y decisiones pueden perderse al reiniciar o redesplegar. Para uso institucional, contrata un disco persistente compatible y configura `DATABASE_PATH=/var/data/catalog.sqlite3` (montaje `/var/data`), o migra a una base de datos gestionada. Revisa los planes y condiciones vigentes de Render. El catálogo inicial se restaura automáticamente si no existe la base. No almacenes datos personales de menores.

## Estructura
- `app.py`: API WSGI Python, SQLite y moderación por token. El servidor local no requiere instalar paquetes; Render usa Gunicorn.
- `index.html`, `static/`: interfaz adaptable y JavaScript.
- `recursos.json`: catálogo inicial.
- `recursos/`: materiales descargables.
- `documentacion/`: propuesta, manual, documentación técnica y guion.
- `render.yaml`: configuración de despliegue.

## Licencias
Código MIT (archivo LICENSE). Materiales originales de demostración CC BY 4.0 (atribución Animal World). Recursos aportados conservan su licencia declarada, sujeta a validación. No se incluyen marcas gráficas institucionales ni materiales externos sin autorización.

## Navegación (versión 2)
Menú con Inicio, propuesta 5W+H (seis vistas individuales), Recursos, Practicar, Aportar, Gestión y Documentación. Cada vista tiene un enlace directo mediante el fragmento de URL; funciona el historial del navegador.

## Versión 3 — actualización del sitio publicado
- Catálogo: diez recursos iniciales (tres PDF, tres tarjetas HTML, tres videos MP4 originales con voz sintética y un juego de memoria).
- Juegos y actividades: tarjetas, memoria y reto de seis preguntas.
- Material de consulta: 24 entradas bilingües, búsqueda local y pronunciación si el navegador admite síntesis de voz.
- Banco: 30 preguntas, filtros, calificación, respuestas y versión imprimible.

Para probar: detener el servidor anterior, abrir esta carpeta y ejecutar `py app.py`. Entrar a http://localhost:8000. Para actualizar Render, subir los archivos de esta versión al mismo repositorio GitHub, conservando la estructura y sin subir `data`, `__pycache__` ni secretos. Confirmar cambios en main; Render actualizará si Auto-Deploy está habilitado; si no, usar Manual Deploy > Deploy latest commit. No hace falta crear otro servicio. Mantener ADMIN_TOKEN en Render. La migración incorpora los recursos nuevos sin borrar aportes existentes si la base de datos persiste. La instancia gratuita puede perder datos nuevos en reinicios; utilizar almacenamiento persistente para uso institucional.

Videos originales: texto bilingüe y voz sintética; no requieren YouTube. Los materiales originales se ofrecen bajo CC BY 4.0. La biblioteca busca únicamente contenidos locales, no Internet.
