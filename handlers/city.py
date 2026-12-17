from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from database.db import save_user_city, get_user_city
from keyboards.main import main_keyboard
from utils.cities import find_city

router = Router()


class CityStates(StatesGroup):
    waiting_city = State()


@router.message(F.text == "🏙 Выбрать город")
async def ask_city(message: Message, state: FSMContext):
    await state.set_state(CityStates.waiting_city)
    await message.answer(
        "Напиши название своего города.\nНапример: Москва"
    )


@router.message(CityStates.waiting_city)
async def save_city(message: Message, state: FSMContext):
    city = find_city(message.text)
    if not city:
        await message.answer(
            "Не нашёл такой город 🤔\n"
            "Попробуй ещё раз, например: Москва"
        )
        return

    await state.clear()
    await save_user_city(message.from_user.id, city)

    await message.answer(
        f"Город сохранён: <b>{city}</b> 🏙",
        reply_markup=main_keyboard(has_city=True),
    )