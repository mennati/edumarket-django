# انتشار پروژه در GitHub

## روش پیشنهادی با Git و ترمینال

1. در GitHub یک مخزن خالی با نام `edumarket-django` بسازید. بهتر است هنگام ساخت، گزینه افزودن README، فایل gitignore یا License را انتخاب نکنید؛ چون همه این فایل‌ها از قبل در پروژه محلی وجود دارند.
2. ترمینال را در پوشه اصلی پروژه، کنار `manage.py` باز کنید.
3. دستورهای زیر را اجرا کنید و نشانی مخزن خود را جایگزین کنید:

```bash
git init
git add .
git status
git commit -m "Initial release: EduMarket Django portfolio"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/edumarket-django.git
git push -u origin main
```

4. پس از پایان Push، صفحه مخزن GitHub را Refresh کنید. محتوای `README.md` در صفحه اول نمایش داده می‌شود.

## نکات مهم پیش از Push

- مطمئن شوید `.env`، `.venv`، `db.sqlite3` و پوشه `media/` در فهرست فایل‌های ارسالی نیستند.
- فایل `.env.example` را نگه دارید؛ این فایل فقط نام متغیرها و مقادیر نمونه را نشان می‌دهد.
- اگر مخزن را Public می‌کنید، اطلاعات شخصی، رمزها، کلیدها، شماره تماس واقعی و داده کاربران را بررسی کنید.
- یک تصویر از صفحه اصلی و یک تصویر از پنل مدیریت تهیه و در پوشه `docs/screenshots/` قرار دهید؛ سپس می‌توانید تصاویر را در README معرفی کنید.

## اگر Git هنوز نصب نیست

Git را از https://git-scm.com/downloads نصب کنید، ترمینال را دوباره باز کنید و با `git --version` نصب را بررسی کنید.

## اگر GitHub احراز هویت خواست

برای HTTPS معمولاً باید از روش احراز هویت مرورگر یا Personal Access Token استفاده کنید؛ رمز عبور عادی حساب GitHub برای Git over HTTPS پذیرفته نمی‌شود. توکن را در کد یا فایل پروژه ذخیره نکنید.
