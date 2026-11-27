from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    FSInputFile,
    BufferedInputFile,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import BANNERS, ADMIN_ID, SUBSCRIPTION_PRICE
from database import *
from keyboards import *
from telethon_checker import is_username_free
from utils.generator import generate_username
from utils.payments import create_invoice
from utils.username_card import evaluate_username, make_username_card

import asyncio


router = Router()


class PromoState(StatesGroup):
    waiting_code = State()


async def send_banner(target, banner_key: str, caption: str, kb=None):
    """
    Отправляет баннер с текстом.

    target может быть объектом Message или CallbackQuery.
    """
    photo = FSInputFile(BANNERS[banner_key])

    if isinstance(target, Message):
        await target.answer_photo(
            photo=photo,
            caption=caption,
            reply_markup=kb,
            parse_mode="HTML",
        )
    else:
        await target.message.answer_photo(
            photo=photo,
            caption=caption,
            reply_markup=kb,
            parse_mode="HTML",
        )
        await target.answer()


async def send_username_result(message: Message, name: str):
    """
    Создаёт PNG-карточку с оценками ника и отправляет её пользователю.
    Сначала удаляет сообщение «Ищу свободный ник...».
    """
    metrics = evaluate_username(name)
    card_bytes = make_username_card(name, metrics)

    caption = (
    "✅ <b>Юзернейм свободен!</b>\n\n"
    f"👤 Имя: <code>{name}</code>\n"
    f"⭐️ Общий балл: <b>{metrics['score']}/100</b>\n"
    f"🗣 Произносимость: <b>{metrics['readability']}/100</b>\n"
    f"💎 Условная редкость: <b>{metrics['rarity']}/100</b>\n"
    f"📈 Условная привлекательность: <b>{metrics['liquidity']}/100</b>\n"
    f"🔗 Ссылка: https://t.me/{name}\n\n"
    "<i>Это приблизительная оценка, не рыночная цена и не гарантия продажи.</i>"
)

    await message.delete()

    await message.answer_photo(
        photo=BufferedInputFile(
            card_bytes,
            filename=f"{name}_rating.png",
        ),
        caption=caption,
        parse_mode="HTML",
        reply_markup=back_kb(),
    )


@router.message(CommandStart())
async def start_handler(message: Message):
    await add_user(message.from_user.id, message.from_user.username)

    is_admin = message.from_user.id == ADMIN_ID

    text = (
        "👤 <b>YahiUser — главное меню</b>\n"
        "───────────────────────\n"
        "Выберите раздел 👇"
    )

    await send_banner(message, "main", text, main_menu_kb(is_admin))


@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.delete()

    is_admin = callback.from_user.id == ADMIN_ID

    text = (
        "👤 <b>YahiUser — главное меню</b>\n"
        "───────────────────────\n"
        "Выберите раздел 👇"
    )

    await send_banner(callback, "main", text, main_menu_kb(is_admin))


@router.callback_query(F.data == "search")
async def search_menu(callback: CallbackQuery):
    await callback.message.delete()

    text = (
        "🔍 <b>Поиск юзернеймов</b>\n"
        "───────────────────────\n"
        "• Фильтр по маске (a?b?c → любые буквы)\n"
        "• Поиск по рейтингу (7/10–10/10)\n"
        "• Ловушка — уведомление, когда ник освободится\n"
        "• Безлимитный поиск без ограничений\n\n"
        "Выберите действие ниже 👇"
    )

    await send_banner(callback, "search", text, search_kb())


@router.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = await get_user(user_id)

    if user_id == ADMIN_ID:
        sub_text = "👑 Админ (безлимит)"
    else:
        sub = await has_active_subscription(user_id)

        if sub and user and user[2]:
            sub_text = f"✅ Активна до {user[2][:10]}"
        elif sub:
            sub_text = "✅ Активна"
        else:
            sub_text = "❌ Нет подписки"

    can_free = await can_use_free_6letter(user_id)
    free_text = "доступна" if can_free else "использована сегодня"

    text = (
        "👤 <b>Профиль</b>\n"
        "───────────────────────\n"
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
        "💎 <b>Премиум подписка</b>\n"
        "───────────────────────\n"
        "С подпиской ты получаешь:\n"
        "• Безлимит на генерацию 5 букв\n"
        "• Безлимит на генерацию 6 букв\n"
        "• Доступ к скрытым функциям\n\n"
        f"💰 Стоимость: ${SUBSCRIPTION_PRICE} / 30 дней"
    )

    await callback.message.answer(
        text,
        reply_markup=subscription_kb(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "referrals")
async def referrals(callback: CallbackQuery):
    await callback.answer("🚧 Раздел в разработке", show_alert=True)


@router.callback_query(F.data == "support")
async def support(callback: CallbackQuery):
    await callback.answer("🆘 Поддержка: @yahimki", show_alert=True)


@router.callback_query(F.data == "pay_sub")
async def pay_sub(callback: CallbackQuery):
    url = await create_invoice(callback.from_user.id)

    if not url:
        await callback.answer(
            "Ошибка создания платежа. Попробуй позже.",
            show_alert=True,
        )
        return

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Оплатить", url=url)],
            [
                InlineKeyboardButton(
                    text="✅ Я оплатил",
                    callback_data="check_payment",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data="back_main",
                )
            ],
        ]
    )

    await callback.message.delete()

    await callback.message.answer(
        "💳 Нажми «Оплатить», затем «Я оплатил» после оплаты.",
        reply_markup=kb,
    )

    await callback.answer()


@router.callback_query(F.data == "check_payment")
async def check_payment(callback: CallbackQuery):
    await callback.answer(
        "Проверка платежа... Если оплата прошла, подписка активируется автоматически.",
        show_alert=True,
    )


@router.callback_query(F.data == "promo")
async def promo_menu(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await callback.message.answer("🎁 Введи промокод сообщением:")

    await state.set_state(PromoState.waiting_code)
    await callback.answer()


@router.message(PromoState.waiting_code)
async def handle_promo_text(message: Message, state: FSMContext):
    code = (message.text or "").strip().upper()
    days = await use_promocode(code)

    if days:
        await set_subscription(message.from_user.id, days)
        await message.answer(
            f"✅ Промокод активирован! Подписка на {days} дней."
        )
    else:
        await message.answer("❌ Неверный или использованный промокод.")

    await state.clear()


@router.callback_query(F.data == "gen_5")
async def gen_5(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not await has_active_subscription(user_id) and user_id != ADMIN_ID:
        await callback.answer("❌ Нужна подписка!", show_alert=True)
        return

    # Закрываем индикатор загрузки на кнопке перед долгим поиском.
    await callback.answer()
    await callback.message.delete()

    status_msg = await callback.message.answer(
        "🔍 Ищу свободный 5-буквенный юзернейм..."
    )

    for _ in range(50):
        name = generate_username(5)

        if await is_username_free(name):
            await send_username_result(status_msg, name)
            return

        await asyncio.sleep(0.3)

    await status_msg.edit_text(
        "😔 Не удалось найти свободный 5-буквенный юзернейм. Попробуй ещё.",
        reply_markup=back_kb(),
    )


@router.callback_query(F.data == "gen_6")
async def gen_6(callback: CallbackQuery):
    user_id = callback.from_user.id

    has_sub = await has_active_subscription(user_id)

    if not has_sub and user_id != ADMIN_ID:
        if not await can_use_free_6letter(user_id):
            await callback.answer(
                "❌ Лимит на сегодня исчерпан. Купи подписку!",
                show_alert=True,
            )
            return

    # Закрываем индикатор загрузки на кнопке перед долгим поиском.
    await callback.answer()
    await callback.message.delete()

    status_msg = await callback.message.answer(
        "🔍 Ищу свободный 6-буквенный юзернейм..."
    )

    for _ in range(50):
        name = generate_username(6)

        if await is_username_free(name):
            if not has_sub and user_id != ADMIN_ID:
                await mark_free_6letter_used(user_id)

            await send_username_result(status_msg, name)
            return

        await asyncio.sleep(0.3)

    await status_msg.edit_text(
        "😔 Не удалось найти свободный 6-буквенный юзернейм. Попробуй ещё.",
        reply_markup=back_kb(),
    )
