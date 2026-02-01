from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import logging

from database import Database
from outline import OutlineVPN
from keyboards import (
    main_menu_kb, plans_kb, back_to_main_kb,
    subscription_kb, cancel_kb
)
import config

logger = logging.getLogger(__name__)

router = Router()

# FSM States
class BroadcastStates(StatesGroup):
    waiting_for_message = State()


# --- User Handlers ---

@router.message(CommandStart())
async def cmd_start(message: Message, db: Database):
    """Handle /start command"""
    user = message.from_user
    await db.add_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    await message.answer(
        config.WELCOME_MESSAGE,
        reply_markup=main_menu_kb(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    """Return to main menu"""
    await callback.message.edit_text(
        config.WELCOME_MESSAGE,
        reply_markup=main_menu_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "plans")
async def show_plans(callback: CallbackQuery):
    """Show available plans"""
    await callback.message.edit_text(
        config.PLANS_MESSAGE,
        reply_markup=plans_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("plan_"))
async def select_plan(callback: CallbackQuery):
    """Handle plan selection and send invoice"""
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    months = int(data_parts[1])
    amount_stars = int(data_parts[2])

    # Create invoice
    prices = [LabeledPrice(label=f"Quazar VPN {months} мес.", amount=amount_stars)]

    plan_name = f"{months} мес." if months == 1 else f"{months} месяцев"
    description = f"Подписка Quazar VPN на {plan_name}. Полная анонимность и скорость света! 🚀"

    await callback.message.answer_invoice(
        title=f"Quazar VPN — {plan_name}",
        description=description,
        payload=f"{months}:{amount_stars}",
        provider_token="",  # Empty for Stars payments
        currency="XTR",  # Telegram Stars
        prices=prices,
        max_tip_amount=0,
        suggested_tip_amounts=[]
    )

    await callback.answer()


@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    """Handle pre-checkout query"""
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def process_successful_payment(message: Message, db: Database, outline: OutlineVPN):
    """Handle successful payment"""
    user_id = message.from_user.id
    payment = message.successful_payment

    # Parse payload
    months, amount_stars = map(int, payment.invoice_payload.split(":"))

    # Save payment to database
    await db.add_payment(
        user_id=user_id,
        amount_stars=amount_stars,
        plan_months=months,
        telegram_charge_id=payment.telegram_payment_charge_id,
        provider_charge_id=payment.provider_payment_charge_id
    )

    # Create Outline access key
    key_data = await outline.create_access_key(user_id)

    if not key_data:
        await message.answer(
            "❌ Ошибка создания ключа. Обратитесь в поддержку @" + config.SUPPORT_USERNAME
        )
        logger.error(f"Failed to create Outline key for user {user_id}")
        return

    key_id = key_data.get("id")
    access_url = key_data.get("accessUrl")

    # Save subscription to database
    await db.add_subscription(
        user_id=user_id,
        outline_key_id=key_id,
        access_url=access_url,
        plan_months=months,
        amount_stars=amount_stars
    )

    # Calculate expiration date
    subscription = await db.get_active_subscription(user_id)
    expires_at = datetime.fromisoformat(subscription['expires_at']).strftime("%d.%m.%Y")

    # Send success message
    await message.answer(
        config.SUBSCRIPTION_ACTIVATED_MESSAGE.format(
            access_url=access_url,
            expires_at=expires_at
        ),
        parse_mode="HTML",
        reply_markup=back_to_main_kb()
    )

    logger.info(f"Subscription activated for user {user_id}, plan {months} months")


@router.callback_query(F.data == "my_subscription")
async def show_subscription(callback: CallbackQuery, db: Database):
    """Show user's subscription"""
    user_id = callback.from_user.id
    subscription = await db.get_active_subscription(user_id)

    if not subscription:
        await callback.message.edit_text(
            config.NO_SUBSCRIPTION_MESSAGE,
            reply_markup=plans_kb(),
            parse_mode="HTML"
        )
    else:
        expires_at = datetime.fromisoformat(subscription['expires_at'])
        days_left = (expires_at - datetime.now()).days

        await callback.message.edit_text(
            config.SUBSCRIPTION_INFO_MESSAGE.format(
                plan_months=subscription['plan_months'],
                days_left=days_left,
                expires_at=expires_at.strftime("%d.%m.%Y"),
                access_url=subscription['access_url']
            ),
            parse_mode="HTML",
            reply_markup=subscription_kb()
        )

    await callback.answer()


@router.callback_query(F.data == "support")
async def show_support(callback: CallbackQuery):
    """Show support contact"""
    await callback.answer(
        f"Поддержка: @{config.SUPPORT_USERNAME}",
        show_alert=True
    )


# --- Admin Handlers ---

@router.message(Command("admin"))
async def cmd_admin(message: Message, db: Database):
    """Show admin statistics"""
    if message.from_user.id != config.ADMIN_ID:
        return

    stats = await db.get_stats()

    text = f"""📊 <b>Статистика Quazar VPN</b>

👥 Всего пользователей: {stats['total_users']}
✅ Активных подписок: {stats['active_subscriptions']}
💰 Общая выручка: {stats['total_revenue_stars']} ⭐

🔥 Держим планку, босс!"""

    await message.answer(text, parse_mode="HTML")


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, state: FSMContext):
    """Start broadcast message"""
    if message.from_user.id != config.ADMIN_ID:
        return

    await message.answer(
        "📢 Отправь сообщение для рассылки всем пользователям:",
        reply_markup=cancel_kb()
    )
    await state.set_state(BroadcastStates.waiting_for_message)


@router.message(BroadcastStates.waiting_for_message)
async def process_broadcast(message: Message, state: FSMContext, db: Database):
    """Process and send broadcast message"""
    if message.from_user.id != config.ADMIN_ID:
        return

    users = await db.get_all_users()
    success_count = 0
    fail_count = 0

    status_msg = await message.answer(f"📤 Отправка... 0/{len(users)}")

    for user_id in users:
        try:
            await message.send_copy(chat_id=user_id)
            success_count += 1
        except Exception as e:
            fail_count += 1
            logger.error(f"Failed to send broadcast to {user_id}: {e}")

        # Update status every 10 users
        if (success_count + fail_count) % 10 == 0:
            await status_msg.edit_text(
                f"📤 Отправка... {success_count + fail_count}/{len(users)}"
            )

    await status_msg.edit_text(
        f"✅ Рассылка завершена!\n\n"
        f"Успешно: {success_count}\n"
        f"Ошибок: {fail_count}"
    )

    await state.clear()


@router.callback_query(F.data == "cancel")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    """Cancel current action"""
    await state.clear()
    await callback.message.edit_text("❌ Отменено")
    await callback.answer()
