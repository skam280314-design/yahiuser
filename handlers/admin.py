# handlers/admin.py
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMIN_ID, BANNERS
from database import *
from keyboards import admin_kb, back_kb

router = Router()

class AdminStates(StatesGroup):
    waiting_promo_code = State()
    waiting_promo_days = State()
    waiting_promo_uses = State()
    waiting_sub_user = State()
    waiting_sub_days = State()
    waiting_remove_sub_user = State()

# ===== Панель по команде /admin =====
@router.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer_photo(
        photo=FSInputFile(BANNERS["admin"]),
        caption="🛡️ Админ-панель",
        reply_markup=admin_kb()
    )

# ===== Панель по кнопке «🛡️ Админ-панель» =====
@router.callback_query(F.data == "admin_panel")
async def admin_panel_cb(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    await callback.message.delete()
    await callback.message.answer_photo(
        photo=FSInputFile(BANNERS["admin"]),
        caption="🛡️ Админ-панель",
        reply_markup=admin_kb()
    )
    await callback.answer()

# ===== Статистика =====
@router.callback_query(F.data == "admin_stats")
async def stats(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    s = await get_stats()
    await callback.message.answer(f"📊 Всего: {s['total']}\n💎 С подпиской: {s['subscribed']}")
    await callback.answer()

# ===== Создать промокод =====
@router.callback_query(F.data == "admin_create_promo")
async def create_promo_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    await callback.message.answer("Введи код промокода:")
    await state.set_state(AdminStates.waiting_promo_code)
    await callback.answer()

@router.message(AdminStates.waiting_promo_code)
async def promo_code(message: Message, state: FSMContext):
    await state.update_data(code=message.text.upper())
    await message.answer("Сколько дней подписки даёт?")
    await state.set_state(AdminStates.waiting_promo_days)

@router.message(AdminStates.waiting_promo_days)
async def promo_days(message: Message, state: FSMContext):
    await state.update_data(days=int(message.text))
    await message.answer("Максимум активаций?")
    await state.set_state(AdminStates.waiting_promo_uses)

@router.message(AdminStates.waiting_promo_uses)
async def promo_uses(message: Message, state: FSMContext):
    data = await state.get_data()
    await create_promocode(data["code"], data["days"], int(message.text))
    await message.answer(f"✅ Промокод {data['code']} создан!")
    await state.clear()

# ===== Выдать подписку =====
@router.callback_query(F.data == "admin_give_sub")
async def give_sub_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    await callback.message.answer("Введи ID пользователя:")
    await state.set_state(AdminStates.waiting_sub_user)
    await callback.answer()

@router.message(AdminStates.waiting_sub_user)
async def sub_user(message: Message, state: FSMContext):
    await state.update_data(user_id=int(message.text))
    await message.answer("Сколько дней выдать?")
    await state.set_state(AdminStates.waiting_sub_days)

@router.message(AdminStates.waiting_sub_days)
async def sub_days(message: Message, state: FSMContext):
    data = await state.get_data()
    await set_subscription(data["user_id"], int(message.text))
    await message.answer(f"✅ Подписка выдана пользователю {data['user_id']} на {message.text} дней.")
    await state.clear()

# ===== Убрать подписку =====
@router.callback_query(F.data == "admin_remove_sub")
async def remove_sub_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    await callback.message.answer("Введи ID пользователя, у которого нужно убрать подписку:")
    await state.set_state(AdminStates.waiting_remove_sub_user)
    await callback.answer()

@router.message(AdminStates.waiting_remove_sub_user)
async def remove_sub_finish(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Нужен числовой ID. Попробуй ещё раз.")
        return

    await remove_subscription(user_id)
    await message.answer(f"✅ Подписка пользователя {user_id} снята.")
    await state.clear()
