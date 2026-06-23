## 3.2.9
- Added a complete in-bot support ticket system; users open and reply to tickets and admins answer, close or reopen them from the admin panel.
- Added admin management for frequently asked questions, including adding and deleting FAQ entries with stable IDs.
- Added configurable contest rewards for price, chart and candle contests; each active contest stores a snapshot of its reward settings.
- Migrated legacy FAQ and ticket records into schema version 6 without data loss.
- Made SUPPORT_USERNAME optional because support is now handled inside the bot.
- Added regression tests for tickets, FAQ administration, migration and custom contest scoring.

## 3.2.8
- Moved signal image creation to a bounded dedicated ThreadPool so Telegram's event loop stays responsive during Pillow rendering.
- Added IMAGE_RENDER_CONCURRENCY configuration with a safe range of 1-4 workers.
- Corrected README installation commands to match the exact final ZIP and directory names.
- Removed pytest, Ruff, Python bytecode caches and the unused pre-filled signal template from the production package.
- Added a regression test proving image creation runs outside the main thread.

## 3.2.7
- Rebuilt signal image generation from scratch using a procedural cinematic tornado theme instead of a pre-filled template.
- Fixed SELL chart direction, dynamic footer/layout height, target overflow, and placeholder/template bleed-through.
- Cleared Ruff issues and refreshed BUY/SELL preview assets.

## 3.2.6
- Integrated the approved cinematic tornado trading-signal artwork as the default signal template.
- Signal images now fill the approved storm design with dynamic side, symbol, entry, stop loss, take profits, risk and handle values.
- Updated BUY and SELL preview images to match the new default template.

## 3.2.5
- Rebuilt the signal-image theme from scratch with a stronger tornado/chaos visual identity.
- Added multiple purple-blue storm vortex elements behind the content.
- Reworked the full layout for symbol, entry, stop loss, risk and stacked TP rows.
- Refreshed BUY and SELL preview assets.

## 3.2.4
- Reworked the signal image background into a visible purple-blue tornado / chaos scene behind the content.
- Increased storm energy in the backdrop while preserving readability of text and pricing cards.
- Refreshed BUY and SELL preview assets.

## 3.2.3
- Replaced the weather-like signal background with a cleaner premium trading-style theme.
- Removed storm-style motifs from the background and switched to a modern abstract market look.
- Updated BUY and SELL preview assets.

## 3.2.2
- Full signal-image theme redesign with a storm-inspired visual system.
- Added wind and storm motifs as part of the core design language, not just small icons.
- Refreshed BUY and SELL preview assets.


## 3.2.1
- Updated signal image design to include wind and storm symbols in the generated artwork.
- Refreshed preview images for BUY and SELL signal cards.

# Changelog

## 3.2.0 — 2026-06-23

- توقف امن Startup در دیتابیس خراب یا ساختار ناسازگار؛ بدون Reset خودکار
- Sanitization کامل خطاهای Preflight و جلوگیری از افشای Token
- اصلاح دکمه بازگشت Conversationهای ماشین‌حساب، سیگنال و تنظیمات VIP
- تأیید تراکنشی VIP پس از ساخت موفق لینک ورود
- قفل هم‌زمانی تأیید سفارش و بازیابی Claimهای نیمه‌تمام
- ثبت و لغو لینک دعوت موقت عملیات Crashشده
- Retry و Backoff اعلان سفارش به ادمین و نتیجه به کاربر
- صفحه‌بندی سفارش‌های معلق و نمایش مجدد تصویر فیش
- تمدید تراکنشی VIP با Unban و لینک تازه
- حفظ تمدید هم‌زمان در Finalize سفارش
- اعتبارسنجی سخت‌گیرانه ساختار دیتابیس و سفارش‌ها
- ترتیب یکتا و سخت‌گیرانه TPها برای BUY/SELL
- پشتیبانی کامل نماد ۲۴کاراکتری بدون Ellipsis در تصویر
- محدودیت ورودی‌های افراطی ماشین‌حساب و Risk
- Retry امن اعلان پایان مسابقات و Prune تاریخچه
- Heartbeat واقعی برای Docker Healthcheck
- سخت‌سازی Systemd و Read-only شدن سورس و Secret برای User سرویس
- حذف Username ثابت از WebApp
- افزایش تست‌ها به ۶۴ سناریو

## 3.1.0 — 2026-06-23

- رفع خطای اعشاری ماشین‌حساب با Decimal
- Retry پایدار و مرحله‌ای حذف VIP منقضی
- ساخت لینک ورود تازه و Unban هنگام تمدید دستی
- مهاجرت داده‌های نسخه‌های قدیمی
- بازطراحی تصویر سیگنال و محدودیت قالب قیمت
- مسابقات زمان‌بندی‌شده و مأموریت دستی
- Docker Named Volume، Systemd و بکاپ Timer
- افزایش تست‌ها به ۴۳ سناریو

## 3.0.1 — 2026-06-23

- بازطراحی تصویر سیگنال براساس نماد واقعی و BUY/SELL
- افزودن نماد دستی بروکر
- اعتبارسنجی جهت Entry، TP و SL

## 3.0.0 — 2026-06-23

- بازسازی جریان اجرا و استقرار
- یکپارچه‌سازی هسته VIP، مسابقات، جوایز و Referral
- افزودن Docker، Systemd، WebApp، تست و Preflight
