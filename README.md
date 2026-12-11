# BENTECH — وب‌سایت خبر و هواشناسی

BENTECH یک داشبورد وب فارسی و واکنش‌گرا برای مرور خبرهای ایران، جهان، فناوری، علم و ورزش و مشاهده وضعیت آب‌وهوای شهرهاست.


<!-- maintenance-status:start -->
> **وضعیت نگهداری:** تست‌های رگرسیون در آخرین چرخه ثبت‌شده موفق بوده‌اند.
> **آخرین به‌روزرسانی مستندات:** 2026-12-11 (UTC)
<!-- maintenance-status:end -->

## قابلیت‌ها

- رابط فارسی با چیدمان راست‌به‌چپ و طراحی واکنش‌گرا
- دسته‌بندی خبرها با منبع و لینک مستقیم ناشر
- جست‌وجوی آب‌وهوای شهرها، دمای فعلی، دمای محسوس، رطوبت، باد و بیشینه/کمینه
- API داخلی برای دریافت امن‌تر داده‌ها از سرویس‌های بیرونی
- وضعیت سلامت سرویس در `/api/health`
- مستندات API در `/docs`

## اجرای محلی

Python 3.11 یا جدیدتر:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

سپس آدرس `http://127.0.0.1:8000` را باز کنید.

## API

| مسیر | کاربرد |
|---|---|
| `GET /api/health` | بررسی سلامت |
| `GET /api/news?topic=iran&limit=12` | خبرها؛ topic یکی از iran, world, technology, science, sports |
| `GET /api/weather?city=Tehran` | آب‌وهوای شهر |

## استقرار روی Render

مخزن را به Render متصل کنید و سرویس Web را از روی `render.yaml` بسازید. فرمان اجرا:

```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

هیچ توکن ربات تلگرام یا کلید API اختصاصی برای نسخه فعلی لازم نیست.

## منابع داده

- خبرها: Google News RSS
- مکان‌یابی و هواشناسی: Open-Meteo

داده‌ها به سرویس‌های بیرونی وابسته‌اند؛ در صورت اختلال آن‌ها ممکن است دریافت خبر یا هواشناسی موقتاً ناموفق باشد.

## توسعه و آزمون

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
pytest -q
```

مجوز پروژه: MIT.
