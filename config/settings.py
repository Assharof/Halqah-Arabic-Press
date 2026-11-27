"""Halqah settings: Arabic department blog."""
import os
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ON_VERCEL = os.environ.get("VERCEL") == "1"


def _deployment_hosts():
    """Hostnames Vercel injects for this deployment, preview, and production URL."""
    hosts = []
    for key in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
        raw = os.environ.get(key, "").strip()
        host = raw.removeprefix("https://").removeprefix("http://").split("/")[0]
        if host and host not in hosts:
            hosts.append(host)
    return hosts


_VERCEL_HOSTS = _deployment_hosts()

_SECRET_KEY = os.environ.get("SECRET_KEY", "").strip()
if ON_VERCEL and not _SECRET_KEY:
    raise RuntimeError("Set SECRET_KEY in the Vercel project environment before deploying.")
SECRET_KEY = _SECRET_KEY or "django-insecure-halqah-dev-only-change-before-deploy"

DEBUG = not ON_VERCEL

ALLOWED_HOSTS = ["127.0.0.1", "localhost", ".vercel.app", *_VERCEL_HOSTS]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_ckeditor_5",
    "blog.apps.BlogConfig",
]

MIDDLEWARE = [
    "config.middleware.DecodePathMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "config.middleware.AdminEnglishMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "blog.context_processors.nav",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

def _postgres_database():
    """Use the hosted Neon database when Vercel has connected it."""
    raw = os.environ.get("DATABASE_POSTGRES_URL_NON_POOLING") or os.environ.get("DATABASE_URL")
    if not raw:
        return None
    parsed = urllib.parse.urlparse(raw)
    sslmode = urllib.parse.parse_qs(parsed.query).get("sslmode", ["require"])[0]
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": parsed.path.lstrip("/"),
        "USER": urllib.parse.unquote(parsed.username or ""),
        "PASSWORD": urllib.parse.unquote(parsed.password or ""),
        "HOST": parsed.hostname or "",
        "PORT": parsed.port or 5432,
        "CONN_MAX_AGE": 0,
        "DISABLE_SERVER_SIDE_CURSORS": True,
        "OPTIONS": {"sslmode": sslmode},
    }


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

_POSTGRES = _postgres_database()
if _POSTGRES:
    DATABASES["default"] = _POSTGRES
elif ON_VERCEL:
    # No hosted database: the bundled file cannot be written.
    _db_path = (BASE_DIR / "db.sqlite3").as_posix()
    DATABASES["default"]["NAME"] = f"file:{_db_path}?mode=ro&immutable=1"
    DATABASES["default"]["OPTIONS"] = {"uri": True}

if ON_VERCEL:
    SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "ar"
TIME_ZONE = "Africa/Algiers"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

CSRF_TRUSTED_ORIGINS = [
    "https://*.vercel.app",
    *[f"https://{host}" for host in _VERCEL_HOSTS],
]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {
        "BACKEND": "blog.storage.DatabaseStorage"
        if _POSTGRES
        else "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

X_FRAME_OPTIONS = "SAMEORIGIN"

CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"
CKEDITOR_5_CONFIGS = {
    "default": {
        "language": {"ui": "en", "content": "ar"},
        "toolbar": [
            "heading",
            "|",
            "bold",
            "italic",
            "underline",
            "link",
            "|",
            "bulletedList",
            "numberedList",
            "blockQuote",
            "|",
            "insertImage",
            "|",
            "undo",
            "redo",
        ],
    }
}
