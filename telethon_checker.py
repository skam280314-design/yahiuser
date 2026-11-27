# telethon_checker.py
from telethon import TelegramClient, functions, errors
from config import API_ID, API_HASH, SESSION_NAME

# Клиент создается один раз
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

async def start_telethon():
    """Запускает клиента (вызывать при старте бота)"""
    await client.start()
    print("Telethon клиент запущен и авторизован.")

async def is_username_free(username: str) -> bool:
    """
    Возвращает True, если имя можно установить.
    False, если занято, продается или невалидно.
    """
    try:
        # Официальный запрос проверки
        result = await client(functions.account.CheckUsernameRequest(username=username))
        # Если ошибки не было, значит имя свободно (result = True)
        return result
    except errors.UsernameOccupiedError:
        # Имя занято обычным пользователем
        return False
    except errors.UsernamePurchaseAvailableError:
        # Имя можно купить на Fragment (не бесплатно)
        return False
    except errors.UsernameInvalidError:
        # Имя невалидно (например, запрещенные символы или зарезервировано)
        return False
    except Exception as e:
        # Любая другая ошибка (сеть, флуд) - считаем, что не свободно, чтобы не спамить
        print(f"Ошибка проверки {username}: {e}")
        return False