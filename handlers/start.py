from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from database.db import get_user_city
from keyboards.main import main_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    city = await get_user_city(message.from_user.id)
    has_city = bool(city)

    if has_city:
        text = (
            f"Привет! 👋 Твой город: <b>{city}</b>.\n"
            "Жми «📍 Категории», чтобы найти места."
        )
    else:
        text = (
            "Привет! 👋 Я VibeCity — бот для поиска мест в твоём городе.\n"
            "Сначала выбери город кнопкой ниже."
        )

    await message.answer(text, reply_markup=main_keyboard(has_city), parse_mode="HTML")