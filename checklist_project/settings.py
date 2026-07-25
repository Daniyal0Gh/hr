import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ---- حتماً قبل از استفاده واقعی این مقدار را عوض کنید ----
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'change-this-secret-key-before-deploying')

DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'

ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '*').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',      
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'checklist_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]





WSGI_APPLICATION = 'checklist_project.wsgi.application'

# ---- دیتابیس ----
# پیش‌فرض: SQLite (بدون نیاز به هیچ تنظیمی، برای اجرا و تست سریع کافی است)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# برای استفاده از همان دیتابیس MySQL که روی هاست ساختید، این بلوک را جایگزین بلوک بالا کنید
# (و پکیج mysqlclient را با pip نصب کنید):
#
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': os.environ.get('DB_NAME', 'your_database_name'),
#         'USER': os.environ.get('DB_USER', 'your_database_user'),
#         'PASSWORD': os.environ.get('DB_PASS', 'your_database_password'),
#         'HOST': os.environ.get('DB_HOST', 'localhost'),
#         'PORT': os.environ.get('DB_PORT', '3306'),
#         'OPTIONS': {'charset': 'utf8mb4'},
#     }
# }

AUTH_PASSWORD_VALIDATORS = []  # این پروژه از سیستم auth داخلی جنگو استفاده نمی‌کند

LANGUAGE_CODE = 'fa-ir'
TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# نشست‌ها (سشن) پایه‌ی ورود کاربر/مدیر/مدیرکل در این پروژه هستند
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_HTTPONLY = True
# اگر روی HTTPS مستقر می‌کنید، این خط را هم فعال کنید:
# SESSION_COOKIE_SECURE = True
