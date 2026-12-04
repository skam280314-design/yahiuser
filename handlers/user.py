# handlers/user.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import BANNERS, ADMIN_ID
from database import *
from keyboards import *
from telethon_checker import is_username_free
from utils.generator import generate_username
from utils.payments import create_invoice
import asyncio

router = Router()

class PromoState(StatesGroup):
    waiting_code = State()

async def send_banner(target, banner_key: str, caption: str, kb=None):
    photo = FSInputFile(BANNERS[banner_key])
    if isinstance(target, Message):
        await target.answer_photo(photo=photo, caption=caption, reply_markup=kb)
    else:
        await target.message.answer_photo(photo=photo, caption=caption, reply_markup=kb)
        await target.answer()

@router.message(CommandStart())
async def start_handler(message: Message):
    await add_user(message.from_user.id, message.from_user.username)
    is_admin = (message.from_user.id == ADMIN_ID)
    await send_banner(message, "main", "👋 Добро пожаловать!\nВыбери действие:", main_menu_kb(is_admin))

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.delete()
    is_admin = (callback.from_user.id == ADMIN_ID)
    await send_banner(callback, "main", "👋 Главное меню:", main_menu_kb(is_admin))

@router.callback_query(F.data == "search")
async def search_menu(callback: CallbackQuery):
    await callback.message.delete()
    await send_banner(callback, "search", "🔍 Выбери длину юзернейма:", search_kb())

@router.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = await get_user(user_id)
    sub = await has_active_subscription(user_id)
    sub_text = f"✅ Активна до {user[2][:10]}" if sub else "❌ Нет подписки"
    can_free = await can_use_free_6letter(user_id)
    free_text = "доступна" if can_free else "использована сегодня"
    text = (
        f"👤 <b>Профиль</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"💎 Подписка: {sub_text}\n"
        f"🎲 Бесплатная генерация 6 букв: {free_text}"
    )
    await callback.message.delete()
    await send_banner(callback, "profile", text, back_kb())

@router.callback_query(F.data == "subscription")
async def subscription(callback: CallbackQuery):
    await callback.message.delete()
    text = (
        "💎 <b>Подписка</b>\n\n"
        "С подпиской ты получаешь:\n"
        "• Безлимит на генерацию 5 букв\n"
        "• Безлимит на генерацию 6 букв\n\n"
        f"💰 Стоимость: ${2} / 30 дней"
    )
    await callback.message.answer(text, reply_markup=subscription_kb())
    await callback.answer()

@router.callback_query(F.data == "pay_sub")
async def pay_sub(callback: CallbackQuery):
    url = await create_invoice(callback.from_user.id)
    if not url:
        await callback.answer("Ошибка создания платежа. Попробуй позже.", show_alert=True)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", url=url)],
        [InlineKeyboardButton(text="✅ Я оплатил", callback_data="check_payment")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")],
    ])
    await callback.message.delete()
    await callback.message.answer("💳 Нажми «Оплатить», затем «Я оплатил» после оплаты.", reply_markup=kb)
    await callback.answer()

@router.callback_query(F.data == "check_payment")
async def check_payment(callback: CallbackQuery):
    await callback.answer("Проверка платежа... Если оплата прошла, подписка активируется автоматически.", show_alert=True)

@router.callback_query(F.data == "promo")
async def promo_menu(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await callback.message.answer("🎁 Введи промокод сообщением:")
    await state.set_state(PromoState.waiting_code)
    await callback.answer()

@router.message(PromoState.waiting_code)
async def handle_promo_text(message: Message, state: FSMContext):
    code = message.text.strip().upper()
    days = await use_promocode(code)
    if days:
        await set_subscription(message.from_user.id, days)
        await message.answer(f"✅ Промокод активирован! Подписка на {days} дней.")
    else:
        await message.answer("❌ Неверный или использованный промокод.")
    await state.clear()

@router.callback_query(F.data == "gen_5")
async def gen_5(callback: CallbackQuery):
    user_id = callback.from_user.id
    if not await has_active_subscription(user_id):
        await callback.answer("❌ Нужна подписка!", show_alert=True)
        return

    await callback.message.delete()
    status_msg = await callback.message.answer("🔍 Ищу свободный 5-буквенный юзернейм...")

    found = False
    for _ in range(50):
        name = generate_username(5)
        if await is_username_free(name):
            await status_msg.edit_text(
                f"✅ <b>Свободен!</b>\n\n"
                f"👤 Юзернейм: <code>{name}</code>\n"
                f"🔗 Ссылка: https://t.me/{name}",
                parse_mode="HTML"
            )
            found = True
            break
        await asyncio.sleep(0.5)

    if not found:
        await send_banner(callback, "error", "😔 Не удалось найти свободный 5-буквенный. Попробуй ещё.", back_kb())

@router.callback_query(F.data == "gen_6")
async def gen_6(callback: CallbackQuery):
    user_id = callback.from_user.id

    has_sub = await has_active_subscription(user_id)
    if not has_sub:
        if not await can_use_free_6letter(user_id):
            await callback.answer("❌ Лимит на сегодня исчерпан. Купи подписку!", show_alert=True)
            return

    await callback.message.delete()
    status_msg = await callback.message.answer("🔍 Ищу свободный 6-буквенный юзернейм...")

    found = False
    for _ in range(50):
        name = generate_username(6)
        if await is_username_free(name):
            if not has_sub:
                await mark_free_6letter_used(user_id)

            await status_msg.edit_text(
                f"✅ <b>Свободен!</b>\n\n"
                f"👤 Юзернейм: <code>{name}</code>\n"
                f"🔗 Ссылка: https://t.me/{name}",
                parse_mode="HTML"
            )
            found = True
            break
        await asyncio.sleep(0.5)

    if not found:
        await send_banner(callback, "error", "😔 Не удалось найти свободный 6-буквенный. Попробуй ещё.", back_kb())
