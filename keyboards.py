from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_kb() -> InlineKeyboardMarkup:
    """Main menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Тарифы", callback_data="plans")],
        [InlineKeyboardButton(text="📱 Моя подписка", callback_data="my_subscription")],
        [InlineKeyboardButton(text="🆘 Поддержка", callback_data="support")]
    ])
    return keyboard

def plans_kb() -> InlineKeyboardMarkup:
    """Plans selection keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 месяц — 499 ⭐", callback_data="plan_1_499")],
        [InlineKeyboardButton(text="6 месяцев — 2499 ⭐ (скидка 16%)", callback_data="plan_6_2499")],
        [InlineKeyboardButton(text="12 месяцев — 3999 ⭐ (скидка 33%)", callback_data="plan_12_3999")],
        [InlineKeyboardButton(text="« Назад", callback_data="back_to_main")]
    ])
    return keyboard

def back_to_main_kb() -> InlineKeyboardMarkup:
    """Back to main menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="« Назад", callback_data="back_to_main")]
    ])
    return keyboard

def subscription_kb() -> InlineKeyboardMarkup:
    """Subscription management keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Продлить", callback_data="plans")],
        [InlineKeyboardButton(text="« Назад", callback_data="back_to_main")]
    ])
    return keyboard

def cancel_kb() -> InlineKeyboardMarkup:
    """Cancel keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]
    ])
    return keyboard
