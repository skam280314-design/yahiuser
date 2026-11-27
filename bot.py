# bot.py
import asyncio
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from database import init_db
from handlers import user, admin
from telethon_checker import start_telethon, client


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


async def main():
    threading.Thread(target=start_health_server, daemon=True).start()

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
