# database.py
from config import ADMIN_ID  # добавь импорт в начале файла

async def has_active_subscription(user_id: int) -> bool:
    # Админ всегда с подпиской
    if user_id == ADMIN_ID:
        return True
    
    user = await get_user(user_id)
    if not user:
        return False
    sub_until = user[2]
    if not sub_until:
        return False
    return datetime.fromisoformat(sub_until) > datetime.now()
    
# database.py
import aiosqlite
from datetime import datetime, timedelta
from config import DB_PATH

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                subscription_until TEXT,
                last_free_6letter TEXT,
                free_6letter_used_today INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS promocodes (
                code TEXT PRIMARY KEY,
                days INTEGER,
                max_uses INTEGER,
                used INTEGER DEFAULT 0
            )
        """)
        await db.commit()

async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            return await cursor.fetchone()

async def add_user(user_id: int, username: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()

async def has_active_subscription(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        return False
    sub_until = user[2]
    if not sub_until:
        return False
    return datetime.fromisoformat(sub_until) > datetime.now()

async def set_subscription(user_id: int, days: int):
    until = (datetime.now() + timedelta(days=days)).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET subscription_until = ? WHERE user_id = ?", (until, user_id))
        await db.commit()

async def can_use_free_6letter(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        await add_user(user_id)
        return True
    last_date = user[3]
    today = datetime.now().date().isoformat()
    if last_date != today:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "UPDATE users SET last_free_6letter = ?, free_6letter_used_today = 0 WHERE user_id = ?",
                (today, user_id)
            )
            await db.commit()
        return True
    return user[4] < 1  # лимит 1 в день

async def mark_free_6letter_used(user_id: int):
    today = datetime.now().date().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET last_free_6letter = ?, free_6letter_used_today = free_6letter_used_today + 1 WHERE user_id = ?",
            (today, user_id)
        )
        await db.commit()

async def create_promocode(code: str, days: int, max_uses: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO promocodes (code, days, max_uses, used) VALUES (?, ?, ?, 0)",
            (code, days, max_uses)
        )
        await db.commit()

async def use_promocode(code: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT days, max_uses, used FROM promocodes WHERE code = ?", (code,)) as cursor:
            row = await cursor.fetchone()
        if not row:
            return None
        days, max_uses, used = row
        if used >= max_uses:
            return None
        await db.execute("UPDATE promocodes SET used = used + 1 WHERE code = ?", (code,))
        await db.commit()
        return days

async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as c:
            total = (await c.fetchone())[0]
        async with db.execute(
            "SELECT COUNT(*) FROM users WHERE subscription_until > ?",
            (datetime.now().isoformat(),)
        ) as c:
            subs = (await c.fetchone())[0]
    return {"total": total, "subscribed": subs}