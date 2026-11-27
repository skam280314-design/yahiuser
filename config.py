# config.py

BOT_TOKEN = "9057458694:AAGv4wKUjbz11PXL1E-o5Fa0NAq-1JdV9_s"
ADMIN_ID = 8572202921  # твой Telegram ID

# --- Данные для Telethon (MTProto) ---
# Получи на https://my.telegram.org -> API development tools
API_ID = 38298246          # ЗАМЕНИ НА СВОЙ
API_HASH = "8ada93ebdfc3a4ffac3b30123d9fff4e" # ЗАМЕНИ НА СВОЙ
SESSION_NAME = "checker_session" # Файл сессии создастся сам

# CryptoBot
CRYPTO_PAY_TOKEN = "686256:AANT8dFFJYwCAl9Jl4jv6O8ieYbKxA5M8YY"  # из @CryptoBot -> Crypto Pay
CRYPTO_PAY_API = "https://pay.crypt.bot/api"

SUBSCRIPTION_PRICE = 2.0
SUBSCRIPTION_DAYS = 30
FREE_6_LETTER_PER_DAY = 1

BANNERS = {
    "main": "banners/main.jpg",
    "search": "banners/search.jpg",
    "profile": "banners/profile.jpg",
    "admin": "banners/admin.jpg",
    "error": "banners/error.jpg",
}
DB_PATH = "bot.db"