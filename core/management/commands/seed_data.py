from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand

from core.models import Organization, OrgAdmin, RespondentUser, Question, Setting

DEFAULT_QUESTIONS = [
    "گزارش ثبت اسناد و CRM و سیستم مالی",
    "گزارش تعداد سرنخ‌های ثبت شده، فرصت فروش و عدم نیازها به صورت روزانه",
    "گزارش حضور در جلسات مهم واحد و یا جلسات مدیران",
    "گزارش از اولویت بندی وظایف، لیست مشتریان و سرنخ‌هایی که باید با آن‌ها تماس گرفته شود",
    "حفظ نظم و آراستگی محیط کار",
    "گزارش امور جاری انجام نشده موکول به روز بعد",
    "گزارش از مشکلات به وجود آمده و ارائه راه حل‌ها",
    "تهیه بک آپ روزانه از CRM، سیستم و نرم‌افزارها",
    "بررسی ایمیل‌ها و پیام‌های فوری و گزارش فعالیت‌های فوری",
    "پیگیری رفع موانع و مشکلات",
    "گزارش پیگیری پیش فاکتورها، گزارش روزانه شارژ مشترکین، تماس در خصوص مشترکین، عدم تمدید، گزارش روزانه نرخ بازگشت مشتری",
    "گزارش از مشکلات و شکایات ذکر شده توسط مشتریان",
    "گزارش از ثبت تیکت‌ها و پیگیری تیکت‌های مشتریان",
    "گزارش روزانه ارسال پیامک یا تماس، تماس‌های از دست رفته و پیگیری آن‌ها",
    "گزارش از برنامه و اهداف روزانه در تقویم کاری و گزارش دریافت پرینت از سوپروایزر و یا مدیر بخش بر اساس اولویت بندی وظایف",
    "گزارش تماس‌های پیگیری مطالبات، موفق یا در حال پیگیری موکول به روز بعد",
    "گزارش و مستند سازی روزانه تجربیات و درس آموخته‌های روز",
    "گزارش راه کار برای افزایش وفاداری مشتریان",
    "گزارش روزانه فعالیت مشترک با بازاریابان",
    "ارائه گزارش و ثبت، پیگیری، تایید حواله‌های خروج از انبار کالاها",
    "ارزیابی گزارش روزانه فعالیت‌های کمپین‌های فروش و میزان موفقیت آن",
    "ارائه گزارش روزانه از بررسی سامانه ستاد و سامانه کشوری مناقصات",
    "جمع آوری مطالبات",
    "ارتباط بین سازمانی با واحد فنی",
]


class Command(BaseCommand):
    help = "راه‌اندازی اولیه: رمز پنل مدیران + یک سازمان نمونه با کاربران و سوالات پیش‌فرض (معادل setup.php)"

    def handle(self, *args, **options):
        if not Setting.objects.filter(name='super_admin_password_hash').exists():
            Setting.objects.create(name='super_admin_password_hash', value=make_password('super1404'))
            self.stdout.write(self.style.SUCCESS("رمز پیش‌فرض پنل مدیران (مدیر کل): super1404"))
        else:
            self.stdout.write("رمز پنل مدیران از قبل تنظیم شده بود.")

        if Organization.objects.exists():
            self.stdout.write("حداقل یک سازمان از قبل وجود دارد — سازمان نمونه ساخته نشد.")
            return

        org = Organization.objects.create(name='واحد امور مشترکین')
        OrgAdmin.objects.create(
            org=org, username='admin1', display_name='مدیر واحد امور مشترکین',
            password_hash=make_password('admin1404'),
        )
        self.stdout.write(self.style.SUCCESS("یک سازمان نمونه با ادمین «admin1» (رمز: admin1404) ساخته شد"))

        for i in range(1, 6):
            RespondentUser.objects.create(
                org=org, username=f'user{i}', display_name=f'نفر {["اول","دوم","سوم","چهارم","پنجم"][i-1]}',
                password_hash=make_password('1234'),
            )
        self.stdout.write(self.style.SUCCESS("۵ کاربر پیش‌فرض ساخته شد (user1 تا user5، رمز 1234)"))

        for i, text in enumerate(DEFAULT_QUESTIONS):
            Question.objects.create(org=org, text=text, sort_order=i)
        self.stdout.write(self.style.SUCCESS("سوالات پیش‌فرض چک‌لیست ساخته شد"))
