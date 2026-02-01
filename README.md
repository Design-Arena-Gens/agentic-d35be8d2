# Quazar VPN - Telegram Bot для продажи VPN подписок

Полнофункциональный Telegram бот для продажи VPN-подписок с интеграцией Outline VPN и оплатой через Telegram Stars.

## 🚀 Возможности

- ✅ Продажа VPN-подписок на 1, 6, 12 месяцев
- ✅ Оплата через Telegram Stars (официальный способ)
- ✅ Автоматическое создание ключей доступа через Outline VPN Manager API
- ✅ База данных SQLite для хранения пользователей, подписок и платежей
- ✅ Админ-панель со статистикой
- ✅ Рассылка сообщений всем пользователям
- ✅ Русский язык с "блатным" уверенным тоном
- ✅ Полное логирование и обработка ошибок

## 📋 Требования

- Python 3.8+
- Telegram Bot Token
- Outline VPN Server с установленным Outline Manager
- Telegram Stars Provider Token (для приема платежей)

## 🔧 Установка

### 1. Клонируйте репозиторий и установите зависимости

```bash
# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка Telegram Bot

1. Создайте бота через [@BotFather](https://t.me/BotFather)
   - Отправьте `/newbot`
   - Придумайте имя и username
   - Сохраните токен бота

2. Включите Telegram Stars Payments:
   - Напишите `/mybots` в @BotFather
   - Выберите вашего бота
   - Payments → Telegram Stars
   - Подключите Telegram Stars
   - Сохраните Provider Token (он будет пустым "", но нужно его активировать)

3. Узнайте ваш Telegram ID:
   - Напишите [@userinfobot](https://t.me/userinfobot)
   - Сохраните ваш ID (это будет ADMIN_ID)

### 3. Настройка Outline VPN Server

#### Вариант A: Использование готового сервера

Если у вас уже есть Outline Manager:

1. Откройте Outline Manager
2. Settings → API Access
3. Скопируйте API URL (формат: `https://IP:PORT/ACCESS_KEY`)
4. Получите SHA256 сертификата (если требуется)

#### Вариант B: Установка нового Outline Server

На Ubuntu/Debian VPS:

```bash
# Установка Outline Server
sudo bash -c "$(wget -qO- https://raw.githubusercontent.com/Jigsaw-Code/outline-server/master/src/server_manager/install_scripts/install_server.sh)"

# После установки вы получите:
# - Management API URL
# - Cert SHA256
```

Скопируйте Management API URL и Cert SHA256.

### 4. Конфигурация бота

Создайте файл `.env` из примера:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
# Telegram Bot Configuration
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
ADMIN_ID=123456789

# Provider Token для Stars (получен из BotFather)
PROVIDER_TOKEN=

# Outline VPN Manager API
OUTLINE_API_URL=https://12.34.56.78:12345/aBcDeFgHiJ
OUTLINE_CERT_SHA256=1234567890ABCDEF...

# Support username (без @)
SUPPORT_USERNAME=your_support_username
```

### 5. Запуск бота

```bash
python main.py
```

Бот запустится и выведет:

```
Starting Quazar VPN Bot...
Database initialized
Connected to Outline server: My Outline Server
Bot started successfully!
```

## 📱 Использование

### Пользовательские команды

- `/start` - Запуск бота и главное меню
- Кнопка "Тарифы" - Показать доступные тарифы
- Кнопка "Моя подписка" - Показать текущую подписку
- Кнопка "Поддержка" - Связаться с поддержкой

### Админ-команды

- `/admin` - Показать статистику (количество пользователей, активных подписок, выручку)
- `/broadcast` - Отправить сообщение всем пользователям

## 💳 Тарифы

По умолчанию настроены следующие тарифы:

- 1 месяц: 499 ⭐
- 6 месяцев: 2499 ⭐ (скидка 16%)
- 12 месяцев: 3999 ⭐ (скидка 33%)

Можно изменить в `config.py`:

```python
PLANS = {
    1: 499,
    6: 2499,
    12: 3999
}
```

## 🔄 Процесс оплаты

1. Пользователь выбирает тариф
2. Telegram отправляет Invoice (счет) на оплату
3. Пользователь оплачивает через Telegram Stars
4. Бот получает уведомление об успешной оплате
5. Бот создает новый ключ доступа через Outline API
6. Ключ сохраняется в базу данных
7. Пользователь получает ключ и инструкцию по подключению

## 🗄️ Структура базы данных

### Таблица `users`
- `user_id` - ID пользователя Telegram
- `username` - Username
- `first_name` - Имя
- `last_name` - Фамилия
- `created_at` - Дата регистрации

### Таблица `subscriptions`
- `id` - ID подписки
- `user_id` - ID пользователя
- `outline_key_id` - ID ключа в Outline
- `access_url` - URL ключа доступа
- `plan_months` - Количество месяцев
- `amount_stars` - Сумма в Stars
- `started_at` - Дата начала
- `expires_at` - Дата окончания
- `is_active` - Активна ли подписка

### Таблица `payments`
- `id` - ID платежа
- `user_id` - ID пользователя
- `amount_stars` - Сумма в Stars
- `plan_months` - Количество месяцев
- `telegram_payment_charge_id` - ID транзакции Telegram
- `provider_payment_charge_id` - ID транзакции провайдера
- `created_at` - Дата платежа

## 🚀 Деплой на VPS

### На Ubuntu/Debian:

```bash
# 1. Обновите систему
sudo apt update && sudo apt upgrade -y

# 2. Установите Python 3.8+
sudo apt install python3 python3-pip -y

# 3. Создайте директорию для бота
mkdir ~/quazar-vpn-bot
cd ~/quazar-vpn-bot

# 4. Загрузите файлы бота (через git или scp)

# 5. Установите зависимости
pip3 install -r requirements.txt

# 6. Настройте .env файл
nano .env

# 7. Запустите бота в screen или tmux
screen -S quazar-bot
python3 main.py
# Ctrl+A+D для выхода из screen
```

### Автозапуск через systemd:

Создайте файл `/etc/systemd/system/quazar-bot.service`:

```ini
[Unit]
Description=Quazar VPN Telegram Bot
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/home/yourusername/quazar-vpn-bot
ExecStart=/usr/bin/python3 /home/yourusername/quazar-vpn-bot/main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Запуск:

```bash
sudo systemctl daemon-reload
sudo systemctl enable quazar-bot
sudo systemctl start quazar-bot
sudo systemctl status quazar-bot
```

## 💰 Переход на криптовалюту (CryptoBot)

Если Telegram Stars не подходят, можно использовать [@CryptoBot](https://t.me/CryptoBot):

### Изменения в коде:

1. Установите библиотеку:
```bash
pip install aiocryptopay
```

2. В `config.py` добавьте:
```python
CRYPTOBOT_TOKEN = "your_cryptobot_api_token"
```

3. Замените обработчик оплаты:

```python
from aiocryptopay import AioCryptoPay, Networks

crypto = AioCryptoPay(token=CRYPTOBOT_TOKEN, network=Networks.MAIN_NET)

# При выборе плана создавайте invoice:
invoice = await crypto.create_invoice(
    asset="USDT",
    amount=10.00,  # Цена в USDT
    description=f"Quazar VPN {months} мес."
)

# Отправляйте пользователю ссылку на оплату:
await message.answer(
    f"Оплатите по ссылке: {invoice.bot_invoice_url}"
)

# Проверяйте статус через webhook или polling
```

## 📊 Мониторинг

Просмотр логов:

```bash
# Если запущено через systemd
sudo journalctl -u quazar-bot -f

# Если запущено через screen
screen -r quazar-bot
```

## 🔒 Безопасность

- ✅ Никогда не коммитьте `.env` файл в git
- ✅ Используйте сильные токены
- ✅ Ограничьте доступ к admin командам через ADMIN_ID
- ✅ Регулярно делайте backup базы данных (`quazar_vpn.db`)
- ✅ Используйте HTTPS для Outline API

## 🐛 Решение проблем

### Бот не создает ключи Outline

1. Проверьте доступность API:
```bash
curl -k https://YOUR_OUTLINE_SERVER:PORT/access-keys
```

2. Убедитесь, что OUTLINE_API_URL правильный

### Ошибка оплаты

1. Проверьте, что Stars активированы в @BotFather
2. Убедитесь, что currency="XTR"
3. Provider token должен быть пустым для Stars

### База данных заблокирована

```bash
# Остановите бота
# Проверьте, нет ли других процессов, использующих БД
lsof quazar_vpn.db
# Перезапустите бота
```

## 📝 Лицензия

MIT License

## 🤝 Поддержка

По вопросам обращайтесь в Telegram: @your_support_username

---

**Примечание**: Этот бот предназначен для легального использования. Убедитесь, что вы соблюдаете законы вашей страны при продаже VPN-услуг.
