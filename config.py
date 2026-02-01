import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
BOT_TOKEN = os.getenv("BOT_TOKEN", "your_bot_token_here")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))
PROVIDER_TOKEN = os.getenv("PROVIDER_TOKEN", "your_provider_token_here")

# Outline VPN
OUTLINE_API_URL = os.getenv("OUTLINE_API_URL", "https://your-outline-server.com:12345")
OUTLINE_CERT_SHA256 = os.getenv("OUTLINE_CERT_SHA256", "")

# Support
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "your_support_username")

# Plans configuration (months: stars)
PLANS = {
    1: 499,
    6: 2499,
    12: 3999
}

# Messages
WELCOME_MESSAGE = """🚀 <b>Добро пожаловать в Quazar VPN</b>

Босс, ты в деле! Полная анонимность на скорости света.
Полная свобода интернета без границ.

Выбери действие:"""

PLANS_MESSAGE = """💸 <b>Тарифы Quazar VPN</b>

Выбирай план, босс:

▫️ <b>1 месяц</b> — 499 ⭐
▫️ <b>6 месяцев</b> — 2499 ⭐ <i>(скидка 16%)</i>
▫️ <b>12 месяцев</b> — 3999 ⭐ <i>(скидка 33%)</i>

Оплата через Telegram Stars ⭐"""

SUBSCRIPTION_ACTIVATED_MESSAGE = """🚀 <b>Босс, подписка активирована!</b>

Твой ключ доступа готов к работе.

<b>Срок действия:</b> {expires_at}

<b>Ключ доступа:</b>
<code>{access_url}</code>

📱 <b>Инструкция по подключению:</b>

1. Скачай Outline Client:
   • iOS: https://apps.apple.com/app/outline-app/id1356177741
   • Android: https://play.google.com/store/apps/details?id=org.outline.android.client
   • Windows/Mac/Linux: https://getoutline.org/get-started/#step-3

2. Открой приложение и нажми "Добавить сервер"

3. Скопируй ключ доступа выше и вставь в приложение

4. Готово! Ты в сети 🔥

Полная анонимность гарантирована."""

NO_SUBSCRIPTION_MESSAGE = """📱 <b>У тебя пока нет активной подписки</b>

Босс, время подключиться к элите!
Выбери тариф и получи полную свободу в сети."""

SUBSCRIPTION_INFO_MESSAGE = """📱 <b>Твоя подписка Quazar VPN</b>

<b>Статус:</b> ✅ Активна
<b>План:</b> {plan_months} мес.
<b>Осталось дней:</b> {days_left}
<b>Истекает:</b> {expires_at}

<b>Ключ доступа:</b>
<code>{access_url}</code>

Всё под контролем, босс! 🔥"""
