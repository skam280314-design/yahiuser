# bot.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from database import init_db
from handlers import user, admin
from telethon_checker import start_telethon, client

async def main():
    await init_db()
    
    # Запускаем Telethon (при первом запуске попросит номер/код в консоли)
    await start_telethon()
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(user.router)
    dp.include_router(admin.router)
    
    print("Бот запущен!")
    try:
        await dp.start_polling(bot)
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())