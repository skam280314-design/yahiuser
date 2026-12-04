# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_kb(is_admin: bool = False):
    buttons = [
        [InlineKeyboardButton(text="🔍 Поиск юзернейма", callback_data="search")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="profile")],
        [InlineKeyboardButton(text="💎 Подписка", callback_data="subscription")],
        [InlineKeyboardButton(text="🎁 Промокод", callback_data="promo")],
    ]
    if is_admin:
        buttons.append([InlineKeyboardButton(text="🛡️ Админ-панель", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def search_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="5 букв (подписка)", callback_data="gen_5")],
        [InlineKeyboardButton(text="6 букв (1 раз в день)", callback_data="gen_6")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")],
    ])

def subscription_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить $2", callback_data="pay_sub")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")],
    ])

def back_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")],
    ])

def admin_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🎁 Создать промокод", callback_data="admin_create_promo")],
        [InlineKeyboardButton(text="💎 Выдать подписку", callback_data="admin_give_sub")],
        [InlineKeyboardButton(text="🚫 Убрать подписку", callback_data="admin_remove_sub")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")],
    ])
