from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from database.db import get_user_city
from keyboards.categories import categories_keyboard
from yandex_service import search_places

router = Router()

CATEGORY_NAMES = {
    "cafes": "Кафе и рестораны",
    "entertainment": "Развлечения",
    "parks": "Парки и природа",
    "games": "Игры и досуг",
    "attractions": "Достопримечательности",
    "shops": "Магазины",
}


@router.message(F.text == "📍 Категории")
async def show_categories(message: Message):
    city = await get_user_city(message.from_user.id)
    if not city:
        await message.answer(
            "Сначала выбери город кнопкой «🏙 Выбрать город»."
        )
        return
    await message.answer(
        f"Выбери категорию для города {city}:",
        reply_markup=categories_keyboard(),
    )


@router.callback_query(F.data.startswith("category:"))
async def select_category(callback: CallbackQuery):
    await callback.answer()

    category_key = callback.data.split(":", maxsplit=1)[1]
    category_name = CATEGORY_NAMES.get(category_key)
    if not category_name:
        await callback.answer("Неизвестная категория.", show_alert=True)
        return

    city = await get_user_city(callback.from_user.id)
    if not city:
        await callback.answer("Сначала выбери город.", show_alert=True)
        return

    places = await search_places(category_key, city, limit=5)
    if not places:
        await callback.message.answer(
            f"В категории «{category_name}» для города {city} "
            "ничего не найдено."
        )
        return

    await callback.message.answer(
        f"🏙 <b>{category_name}</b> в городе {city}:"
    )

    for i, place in enumerate(places, 1):
        caption = (
            f"{i}. <b>{place['name']}</b>\n"
            f"📍 {place['address']}\n"
            + (f"⭐ {place['rating']}\n" if place['rating'] else "")
            + f'<a href="{place["map_link"]}">Перейти в карточку</a>'
        )
        if place["photo_url"]:
            try:
                await callback.message.answer_photo(
                    photo=place["photo_url"],
                    caption=caption,
                )
                continue
            except Exception:
                pass
        await callback.message.answer(caption)