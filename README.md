# Celebra — MVP
Aplicación web en español con Flask, SQLite y JavaScript, sin servicios de pago obligatorios.

## Ejecutar en Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:ADMIN_KEY = (python -c "import secrets; print(secrets.token_urlsafe(32))")
$env:ADMIN_KEY
.\.venv\Scripts\python.exe app.py
```
Abre http://localhost:8000. Guarda la clave de administración en un lugar seguro y reutilízala en siguientes arranques.

## Publicación
En un servidor Python con HTTPS, define ADMIN_KEY, DATABASE_PATH (ruta a un volumen persistente) y ejecuta `gunicorn --bind 0.0.0.0:8000 app:app`. Comparte la URL HTTPS por WhatsApp solo con los invitados. No uses el servidor de desarrollo Flask en Internet. Un alojamiento estático como GitHub Pages no ejecuta el backend.

## Flujo
En Organizador, configura nombre y fechas; los valores iniciales son ejemplos editables. Los amigos votan y proponen aportaciones. El resumen calcula disponibilidad por personas y grupos, señalando todos los empates. El organizador selecciona la fecha definitiva y los asistentes vuelven para confirmar. El menú entonces muestra aportaciones confirmadas. Cambiar la fecha definitiva reinicia las confirmaciones. Las respuestas se guardan en SQLite; el navegador conserva un token para editarlas. Si se borra el almacenamiento local o se cambia de dispositivo, no se recupera esa identidad automáticamente.

## Límites
MVP para un único evento; no tiene autenticación individual, invitaciones únicas, recuperación de identidad, protección antiabuso, borrado desde interfaz, IA generativa, ni notificaciones automáticas. Los nombres/alias y las aportaciones son visibles a quien tenga acceso a la URL. Antes de una publicación amplia, añadir control de acceso, limitación de peticiones, copias de seguridad y gestión de borrado. No se solicitan alergias ni otros datos sensibles. Las alertas de menú son reglas deterministas, no recomendaciones de cantidades. No se ha desplegado en ningún servidor externo.

## Render (demostración gratuita)
Sube los archivos de esta carpeta a la raíz de un repositorio GitHub privado. En Render crea un Blueprint y conecta el repositorio para usar render.yaml, o crea un Web Service manualmente con Python, build `pip install -r requirements.txt` y start `gunicorn --bind 0.0.0.0:$PORT app:app`. Define ADMIN_KEY como secreto aleatorio y DATABASE_PATH como /tmp/celebra.db. Consulta ADMIN_KEY en Environment para usar el panel de organizador. El plan Free NO conserva SQLite: no usar para respuestas reales. Para persistencia, cambia a un servicio de pago, añade un disco con punto de montaje /var/data y configura DATABASE_PATH=/var/data/celebra.db, o migra a una base de datos externa. No compartas la clave de administración ni la guardes en Git. La URL pública expone las aportaciones; usa solo datos ficticios hasta añadir control de acceso de invitados.
