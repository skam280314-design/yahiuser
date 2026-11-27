# utils/payments.py
import aiohttp
from config import CRYPTO_PAY_TOKEN, CRYPTO_PAY_API, SUBSCRIPTION_PRICE

async def create_invoice(user_id: int) -> str | None:
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    payload = {
        "asset": "USDT",
        "amount": str(SUBSCRIPTION_PRICE),
        "description": "Подписка на 1 месяц",
        "payload": f"sub_{user_id}",
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{CRYPTO_PAY_API}/createInvoice", json=payload, headers=headers) as resp:
            data = await resp.json()
            if data.get("ok"):
                return data["result"]["pay_url"]
    return None

async def check_invoice(invoice_id: int) -> bool:
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{CRYPTO_PAY_API}/getInvoices?invoice_ids={invoice_id}", headers=headers) as resp:
            data = await resp.json()
            if data.get("ok") and data["result"]["items"]:
                return data["result"]["items"][0]["status"] == "paid"
    return False