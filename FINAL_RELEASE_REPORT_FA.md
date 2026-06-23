# گزارش Release نهایی 3.2.9

این بسته برای استقرار تک‌نمونه‌ای روی VPS آماده شده است.

## نتیجه

- ۶۹ تست خودکار موفق
- Ruff بدون خطا
- Bandit بدون یافته امنیتی
- Pip check بدون وابستگی خراب
- Compile و Parse تمام فایل‌های Python موفق
- Preflight آفلاین و تست Permission موفق
- Heartbeat و Healthcheck واقعی موفق
- Backup با مسیر سفارشی موفق
- تولید تصویر BUY/SELL با نماد واقعی، ۱۰ TP و ورودی مرزی موفق
- دیتابیس خراب Fail-closed و بدون Reset خودکار
- تأیید و تمدید VIP تراکنشی و قابل Retry
- Docker Named Volume و Systemd سخت‌گیری‌شده

## مرحله‌ای که روی VPS انجام می‌شود

به‌دلیل نبود Token و کانال واقعی در محیط ساخت، تست End-to-End تلگرام باید بعد از ورود مقادیر `.env` با دستور زیر اجرا شود:

```bash
python scripts/preflight.py --online
```

Docker Engine نیز در محیط ساخت موجود نبود؛ Build نهایی Image روی VPS انجام می‌شود:

```bash
docker compose up -d --build
```

- تصویرسازی سیگنال در ThreadPool محدود اجرا می‌شود و Event Loop ربات را متوقف نمی‌کند.
- بسته نهایی فاقد `.pytest_cache`، `.ruff_cache`، `__pycache__` و فایل‌های `.pyc` است.
- نام فایل و پوشه نصب در README با بسته واقعی یکسان است.
