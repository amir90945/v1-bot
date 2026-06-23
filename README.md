# VordexFX PRO Bot 3.2.9 — نسخه نهایی آماده VPS

این Release برای اجرای پایدار **یک نمونه ربات** روی Ubuntu/Debian VPS آماده شده است. مسیرهای حساس پرداخت، تأیید VIP، انقضا، تمدید، دیتابیس، تصویرسازی، مسابقات و استقرار در این نسخه سخت‌گیری و تست شده‌اند.

## مهم‌ترین اصلاحات 3.2.9

- دیتابیس خراب یا بدساخت دیگر با دیتابیس خالی جایگزین نمی‌شود؛ Startup به‌صورت امن متوقف می‌شود.
- خطاهای Preflight هیچ‌وقت Bot Token را در خروجی نمایش نمی‌دهند.
- دکمه بازگشت ماشین‌حساب، ارسال سیگنال و تنظیمات VIP در Conversationها درست کار می‌کند.
- تأیید سفارش VIP تراکنشی است: تا لینک ورود معتبر ساخته نشود، سفارش Approved و VIP فعال نمی‌شود.
- قفل پردازش سفارش از تأیید هم‌زمان دو ادمین جلوگیری می‌کند.
- لینک موقت عملیات تأیید نیمه‌تمام ثبت و هنگام بازیابی لغو می‌شود.
- اعلان سفارش و نتیجه تأیید/رد با Retry و Backoff ارسال می‌شود.
- پنل سفارش‌ها صفحه‌بندی دارد و تصویر فیش از داخل پنل قابل مشاهده است.
- تمدید دستی فقط پس از آماده‌شدن Unban و لینک تازه ثبت می‌شود.
- حذف VIP منقضی در دو مرحله Ban/Unban با Retry پایدار انجام می‌شود.
- محاسبات حجم با `Decimal` انجام می‌شوند و مثال استاندارد EURUSD دقیقاً `0.10` لات می‌دهد.
- ورودی‌های عددی افراطی، `NaN`، `Infinity` و Scientific notation نامعتبر کنترل می‌شوند.
- تصویر سیگنال همان نماد و BUY/SELL انتخاب‌شده را نمایش می‌دهد.
- نماد ۲۴کاراکتری، هندل ۳۲کاراکتری، قیمت حداکثری و ۱ تا ۱۰ TP بدون بریدگی پشتیبانی می‌شوند.
- TPها باید یکتا و در BUY صعودی و در SELL نزولی باشند.
- پایان مسابقات، اعلان ادمین، Retry اعلان، تاریخچه و رتبه مساوی اصلاح شده‌اند.
- پشتیبانی به‌صورت تیکت داخلی است؛ کاربر تیکت ثبت می‌کند و ادمین از پنل ربات پاسخ می‌دهد، می‌بندد یا دوباره باز می‌کند.
- ادمین می‌تواند سوالات متداول را از پنل اضافه یا حذف کند.
- امتیاز مسابقه‌های قیمت، چارت و رتبه‌های اول تا سوم کندل از پنل ادمین قابل تنظیم است.
- Docker از Named Volume و Healthcheck واقعی Event Loop استفاده می‌کند.
- Systemd سورس و `.env` را برای کاربر سرویس Read-only نگه می‌دارد؛ فقط `data` و `logs` قابل نوشتن‌اند.
- بکاپ روزانه، قفل تک‌نمونه‌ای، Rate Limit و مهاجرت داده‌های نسخه‌های قدیمی فعال‌اند.

## نیازمندی VPS

- Ubuntu 22.04/24.04 یا Debian 12/13
- حداقل 1 vCPU و 1GB RAM
- دسترسی Root یا Sudo
- Docker Compose **یا** Python 3.11+
- ربات به‌عنوان Admin در کانال عمومی و خصوصی

مجوزهای لازم در کانال خصوصی:

- Invite Users
- Ban/Restrict Members

مجوز لازم در کانال عمومی:

- Post Messages

## تنظیم Environment

```bash
cp .env.example .env
nano .env
```

حداقل مقادیر لازم:

```env
BOT_TOKEN=توکن_واقعی_ربات
ADMIN_IDS=123456789
PUBLIC_CHANNEL_ID=-1001111111111
PRIVATE_CHANNEL_ID=-1002222222222
BOT_USERNAME=YourBotUsername
SIGNAL_BRAND_NAME=VORDEXFX
SIGNAL_BRAND_HANDLE=VordexFX
```

`.env` و Token واقعی داخل فایل ZIP قرار ندارند.

## اجرای پیشنهادی با Docker

```bash
unzip VordexFX_PRO_Bot_v3.2.9_VPS_READY.zip
cd VordexFX_PRO_Bot_v3.2.9_VPS_READY
cp .env.example .env
nano .env

docker compose build
docker compose run --rm bot python scripts/preflight.py --online
docker compose up -d
docker compose logs -f bot
```

بررسی وضعیت:

```bash
docker compose ps
docker inspect --format='{{json .State.Health}}' vordex-bot
```

توقف و شروع:

```bash
docker compose stop
docker compose start
```

آپدیت نسخه بدون حذف داده:

```bash
docker compose down
docker compose build --no-cache
docker compose up -d
```

داده‌ها در Named Volumeهای `vordex_data` و `vordex_logs` می‌مانند. برای حذف کامل داده‌ها از `docker compose down -v` استفاده نکنید، مگر اینکه واقعاً قصد پاک‌کردن دیتابیس را داشته باشید.

بکاپ دستی:

```bash
docker compose exec bot python scripts/backup.py
```

## نصب با Systemd

```bash
unzip VordexFX_PRO_Bot_v3.2.9_VPS_READY.zip
cd VordexFX_PRO_Bot_v3.2.9_VPS_READY
sudo bash scripts/install-systemd.sh
sudo nano /opt/vordex/.env
sudo -u vordex /opt/vordex/.venv/bin/python /opt/vordex/scripts/preflight.py --online
sudo systemctl start vordex-bot vordex-backup.timer
sudo systemctl status vordex-bot
journalctl -u vordex-bot -f
```

اسکریپت نصب:

- Python، venv، Pip، CA certificate، rsync و فونت تصویر را نصب می‌کند.
- سورس و Virtualenv را متعلق به Root و فقط خواندنی برای ربات نگه می‌دارد.
- `.env` را با مالک `root:vordex` و Permission برابر `0640` نگه می‌دارد.
- فقط `data` و `logs` را به کاربر سرویس می‌دهد.
- Preflight را قبل از هر Start اجرا می‌کند.
- Timer بکاپ روزانه را فعال می‌کند.

## تنظیم روش پرداخت

خرید VIP تا تکمیل همه موارد زیر غیرفعال می‌ماند:

- مبلغ اشتراک
- مدت اشتراک
- شماره کارت ۱۶رقمی
- نام صاحب حساب

از مسیر زیر تنظیم کنید:

```text
پنل مدیریت ← تنظیمات VIP
```

پس از تنظیم، بررسی سخت‌گیرانه:

```bash
python scripts/preflight.py --online --strict-payment
```

## روند تأیید VIP

1. کاربر تصویر فیش را ارسال می‌کند.
2. سفارش با وضعیت `pending` ذخیره می‌شود.
3. فیش برای ادمین‌ها ارسال و داخل پنل سفارش‌ها قابل مشاهده است.
4. با زدن تأیید، سفارش به‌طور موقت قفل می‌شود.
5. ربات Unban و لینک یک‌بارمصرف دارای تاریخ انقضا می‌سازد.
6. فقط پس از موفقیت لینک، VIP و سفارش در یک تراکنش ثبت می‌شوند.
7. اگر شبکه یا دسترسی کانال خطا دهد، سفارش Pending می‌ماند و VIP فعال نمی‌شود.
8. پیام نتیجه با Retry برای کاربر ارسال می‌شود.


## تصویرسازی غیرمسدودکننده با Thread

ساخت تصویر با Pillow داخل ThreadPool اختصاصی انجام می‌شود تا Event Loop تلگرام هنگام رندر تصویر قفل نشود. تعداد رندرهای هم‌زمان با این مقدار کنترل می‌شود:

```env
IMAGE_RENDER_CONCURRENCY=2
```

برای VPS یک‌هسته‌ای مقدار `1` و برای VPS معمولی ۱ تا ۲ هسته مقدار `2` پیشنهاد می‌شود. مقدار ورودی به‌صورت امن بین ۱ تا ۴ محدود شده است.

## تصویر سیگنال

مسیر:

```text
پنل مدیریت ← ارسال سیگنال
```

قوانین:

- نماد ۲ تا ۲۴ کاراکتر و شامل حروف، عدد و `./:_-` است.
- همان متن نماد ادمین در تصویر نمایش داده می‌شود.
- BUY سبز و صعودی؛ SELL قرمز و نزولی است.
- BUY: `SL < Entry < TP1 < TP2 ...`
- SELL: `SL > Entry > TP1 > TP2 ...`
- TP تکراری پذیرفته نمی‌شود.
- قیمت‌ها حداکثر ۱۲ رقم صحیح و ۱۰ رقم اعشار دارند.
- Risk مثبت و حداکثر ۲۰٪ است.
- ۱ تا ۱۰ هدف پشتیبانی می‌شود.

## دیتابیس و بازیابی

- ذخیره اتمیک با `os.replace` و `fsync`
- Copy-on-Write و Rollback تراکنش ناموفق
- Permission فایل `0600`
- ۷ بکاپ روزانه داخلی
- بکاپ دستی با نگهداری ۳۰روزه
- مهاجرت نسخه‌های قدیمی
- اعتبارسنجی ساختار قبل از Startup
- توقف امن در خرابی به‌جای Reset خودکار
- قفل OS برای جلوگیری از اجرای دو Process

اگر Startup با خطای دیتابیس متوقف شد، فایل اصلی دست‌نخورده می‌ماند. از آخرین فایل مسیر `data/backups` بازیابی کنید و سپس Preflight را دوباره اجرا کنید.

این ساختار برای یک Process مناسب است. برای چند Replica یا حجم بسیار بالا باید PostgreSQL جایگزین JSON شود.

## VIP منقضی و تمدید

- Job انقضا کاربران منقضی را پیدا می‌کند.
- Ban و Unban جداگانه ثبت می‌شوند.
- خطای موقت با Backoff دوباره تلاش می‌شود.
- اگر Ban موفق و Unban ناموفق باشد، اجرای بعدی از Unban ادامه می‌دهد.
- تمدید دستی فقط بعد از ساخت لینک تازه Commit می‌شود.

## مسابقات

- هر کاربر یک پاسخ در هر مسابقه دارد.
- ورودی‌های غیرمحدود مانند `NaN` و `Infinity` رد می‌شوند.
- پایان زمان به `awaiting_result` می‌رود.
- اعلان پایان فقط پس از ارسال موفق نهایی می‌شود و در شکست Retry دارد.
- مسابقات قدیمی به تاریخچه محدود منتقل می‌شوند تا دیتابیس بی‌نهایت رشد نکند.
- پیش‌بینی‌های مساوی، رتبه و امتیاز مساوی می‌گیرند.

## WebApp

WebApp فعلی یک Launcher امن برای Deep Link بخش‌های زیر است:

- ماشین‌حساب
- VIP
- آموزش
- مسابقات

بدون پارامتر نام ربات، دکمه‌ها غیرفعال می‌مانند و به Username ثابت یا اشتباه هدایت نمی‌شوند.

فعال‌سازی اختیاری:

```bash
docker compose --profile webapp up -d
```

سرویس روی `127.0.0.1:8080` است و باید پشت Reverse Proxy با HTTPS قرار گیرد.

## Preflight و Healthcheck

آفلاین:

```bash
python scripts/preflight.py
```

آنلاین:

```bash
python scripts/preflight.py --online
```

سخت‌گیرانه همراه پرداخت:

```bash
python scripts/preflight.py --online --strict-payment
```

Preflight بررسی می‌کند:

- Environment و شناسه‌ها
- ساختار و قابلیت مهاجرت دیتابیس
- قابلیت نوشتن DB، Log، Backup و Heartbeat
- اعتبار Token بدون نمایش آن در خطا
- تطابق BOT_USERNAME
- Admin بودن و مجوزهای لازم کانال‌ها
- تکمیل تنظیمات پرداخت در حالت Strict

Healthcheck Docker، Heartbeat واقعی Event Loop و زنده‌بودن PID را بررسی می‌کند؛ صرفاً وجود فایل یا صحت تنظیمات را Healthy اعلام نمی‌کند.

## تست توسعه

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
ruff check .
bandit -r bot.py config.py core modules scripts
python -m compileall -q bot.py config.py core modules scripts tests
```

این Release دارای **۶۴ تست خودکار موفق** است.

## نکات امنیتی

- `.env` و Token را در Git یا چت عمومی قرار ندهید.
- تنها یک نمونه ربات را روی دیتابیس JSON اجرا کنید.
- بکاپ را دوره‌ای به فضایی خارج از VPS منتقل کنید.
- بعد از تغییر مجوز کانال‌ها، `preflight.py --online` را اجرا کنید.
- برای Production از کاربر Root جهت اجرای خود ربات استفاده نکنید.
