from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_keyboard(has_city: bool) -> ReplyKeyboardMarkup:
    if not has_city:
        rows = [[KeyboardButton(text="🏙 Выбрать город")]]
    else:
        rows = [
            [KeyboardButton(text="📍 Категории"), KeyboardButton(text="📋 Меню")],
        ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)