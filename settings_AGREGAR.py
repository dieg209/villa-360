# ===== En villa_allende/settings.py haz estos cambios =====
import os   # (arriba, junto a los otros imports)

# 1) Agrega la app en INSTALLED_APPS:
#    INSTALLED_APPS = [ ... , 'sitio', ]

# 2) Idioma y zona horaria:
LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'

# 3) Archivos estáticos y de usuario (imágenes que subes desde el admin):
STATIC_URL = 'static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# 4) Permite mostrar el admin dentro de tu página (iframe en /panel/):
X_FRAME_OPTIONS = 'SAMEORIGIN'

# 5) Tu llave de Google Maps (Maps JavaScript API). Consíguela en Google Cloud Console:
GOOGLE_MAPS_API_KEY = 'PON_AQUI_TU_API_KEY'
