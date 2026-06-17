from .base import *

# ─── Debug ────────────────────────────────────────────────────────────────────
DEBUG = False

# ─── Staging API URL ──────────────────────────────────────────────────────────
API_BASE_URL = os.environ.get('API_BASE_URL', 'https://staging-api.flowcraft.io')
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'https://staging.flowcraft.io')

# ─── Database — PostgreSQL (staging) ──────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', ''),
        'USER': os.environ.get('DB_USER', ''),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'OPTIONS': {
            'connect_timeout': 10,
        },
    }
}

# ─── CORS ─────────────────────────────────────────────────────────────────────
CORS_ALLOWED_ORIGINS = os.environ.get(
    'CORS_ALLOWED_ORIGINS', 'https://staging.flowcraft.io'
).split(',')

# ─── Security ─────────────────────────────────────────────────────────────────
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# ─── Logging — INFO level for staging ────────────────────────────────────────
LOGGING['root']['level'] = 'INFO'
