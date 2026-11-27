# utils/checker.py
import aiohttp
import asyncio

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

async def check_telegram(session: aiohttp.ClientSession, username: str) -> bool:
    """True если свободен в Telegram"""
    try:
        async with session.get(f"https://t.me/{username}", headers=HEADERS, timeout=10) as resp:
            text = await resp.text()
            if "tgme_action_button_new" in text or "View in Telegram" in text:
                return False
    except Exception:
        return False
    return True

async def check_fragment(session: aiohttp.ClientSession, username: str) -> bool:
    """True если свободен на Fragment (не продаётся/не занят)"""
    try:
        async with session.get(f"https://fragment.com/username/{username}", headers=HEADERS, timeout=10) as resp:
            text = (await resp.text()).lower()
            for word in ["unavailable", "sold", "auction", "for sale", "on sale"]:
                if word in text:
                    return False
    except Exception:
        return False
    return True

async def is_username_free(username: str) -> bool:
    async with aiohttp.ClientSession() as session:
        tg_free = await check_telegram(session, username)
        if not tg_free:
            return False
        await asyncio.sleep(1)  # задержка, чтобы не забанили
        fr_free = await check_fragment(session, username)
        return fr_free