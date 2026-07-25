# چک‌لیست روزانه — نسخه جنگو (Django)

این نسخه دقیقاً همان قابلیت‌های نسخه‌ی PHP رو داره (کاربر عادی / مدیر هر سازمان / مدیر کل، چند سازمانی، تاریخ شمسی، گزارش جمع‌شونده، منوی کناری) فقط بک‌اندش با پایتون/جنگو نوشته شده. رابط کاربری (HTML/CSS/JS) عملاً همونه، فقط آدرس‌های API عوض شده.

## ساختار پروژه
```
manage.py
checklist_project/       تنظیمات و URL اصلی جنگو
core/
  models.py               مدل‌های Organization, OrgAdmin, RespondentUser, Question, Submission, Setting
  views.py                همه‌ی endpointهای API (معادل api.php)
  urls.py                 مسیرهای /api/...
  management/commands/seed_data.py   معادل setup.php — داده‌های اولیه را می‌سازد
  templates/core/index.html          کل رابط کاربری (تک‌فایلی)
```

## اجرا روی سیستم خودتان (برای تست)

```bash
python3 -m venv venv
source venv/bin/activate      # ویندوز: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_data     # می‌سازد: رمز پنل مدیران (super1404) + یک سازمان نمونه با ادمین admin1/admin1404 و ۵ کاربر user1..user5/1234

python manage.py runserver
```
بعد آدرس `http://127.0.0.1:8000/` را باز کنید.

پیش‌فرض دیتابیس SQLite است (بدون نیاز به هیچ تنظیمی). اگر می‌خواهید همان دیتابیس MySQL که روی هاست ساختید استفاده شود، بخش DATABASES در `checklist_project/settings.py` را طبق راهنمای داخل همان فایل عوض کنید و `mysqlclient` را نصب کنید.

## نکته مهم درباره‌ی هاست اشتراکی (cPanel)
بر خلاف نسخه‌ی PHP، جنگو یک اپلیکیشن پایتونی (WSGI) است و **اکثر هاست‌های اشتراکی معمولی از آن پشتیبانی نمی‌کنند**، مگر اینکه هاست شما امکان "Setup Python App" (که بعضی از هاست‌های cPanel جدید دارند، معمولاً با mod_passenger) را داشته باشد. اگر چنین امکانی دارید:
1. از پنل هاست یک اپ پایتونی جدید بسازید و پوشه‌ی این پروژه را در مسیرش قرار دهید.
2. `requirements.txt` را نصب کنید (پنل معمولاً یک دکمه‌ی "Run Pip Install" دارد).
3. فایل `passenger_wsgi.py` را که هاست می‌خواهد بسازید و در آن `application` را از `checklist_project.wsgi` ایمپورت کنید (نمونه پایین).
4. `python manage.py migrate` و `python manage.py seed_data` را از طریق ترمینال هاست اجرا کنید.

نمونه `passenger_wsgi.py`:
```python
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'checklist_project.settings')
from checklist_project.wsgi import application
```

اگر هاست شما این امکان را ندارد، ساده‌ترین راه استقرار روی **VPS** خودتان است (پایین توضیح داده شده) — که برای جنگو مسیر رایج‌تر و مطمئن‌تری هم هست.

## استقرار روی VPS (پیشنهاد اصلی)

```bash
# روی سرور اوبونتو/دبیان
sudo apt update && sudo apt install python3-venv python3-pip nginx -y

# پروژه را آپلود کنید (مثلاً به /var/www/checklist)
cd /var/www/checklist
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt gunicorn

python manage.py migrate
python manage.py seed_data
python manage.py collectstatic --noinput
```

سپس یک سرویس systemd برای gunicorn بسازید (`/etc/systemd/system/checklist.service`):
```ini
[Unit]
Description=Checklist Django app
After=network.target

[Service]
WorkingDirectory=/var/www/checklist
ExecStart=/var/www/checklist/venv/bin/gunicorn checklist_project.wsgi:application --bind 127.0.0.1:8001
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable --now checklist
```

و در Nginx یک reverse proxy به `127.0.0.1:8001` بسازید و با Certbot گواهی SSL رایگان بگیرید. اگر با تنظیم Nginx/سرویس‌ها آشنا نیستید، پنل‌های گرافیکی مثل **aaPanel** یا **CyberPanel** این کار (از جمله ساخت اپ پایتونی، دامنه و SSL) را چند-کلیکی انجام می‌دهند.

## قبل از استفاده‌ی واقعی
- در `checklist_project/settings.py`، مقدار `SECRET_KEY` را حتماً عوض کنید و `DEBUG = False` کنید.
- `ALLOWED_HOSTS` را به دامنه‌ی واقعی‌تان محدود کنید.
- روی HTTPS، خط `SESSION_COOKIE_SECURE = True` را در settings.py فعال کنید.
- رمزهای پیش‌فرض (`super1404`, `admin1404`, `1234`) را از داخل خود برنامه تغییر دهید.

## تفاوت‌های فنی با نسخه PHP (برای اطلاع، نه نگرانی)
- رمزها با الگوریتم هش داخلی جنگو (PBKDF2) ذخیره می‌شوند، نه bcrypt؛ از نظر امنیتی هم‌تراز است.
- endpointهای API به‌جای `api.php?action=...` حالا مسیرهای جدا مثل `/api/admin/login/` هستند؛ رابط کاربری خودش این تغییر را در نظر گرفته و نیازی به دستکاری شما نیست.
- این endpointها با `csrf_exempt` علامت‌گذاری شده‌اند (چون بر پایه‌ی سشن ساده کار می‌کنند، درست مثل نسخه‌ی PHP که اصلاً CSRF token نداشت). برای یک ابزار داخلی سازمانی کافی است؛ اگر می‌خواهید سخت‌گیرانه‌تر شود، می‌شود بعداً احراز هویت مبتنی بر توکن (مثل DRF + JWT) اضافه کرد.
