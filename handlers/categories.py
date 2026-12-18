from html import escape

import aiohttp
from aiogram import F, Router
from aiogram.types import BufferedInputFile, CallbackQuery, Message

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
        await message.answer("Сначала выбери город кнопкой «🏙 Выбрать город».")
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
            f"В категории «{category_name}» для города {city} ничего не найдено.",
            parse_mode="HTML",
        )
        return

    await callback.message.answer(
        f"🏙 <b>{category_name}</b> в городе {city}:",
        parse_mode="HTML",
    )

    for i, place in enumerate(places, 1):
        caption = (
            f"{i}. <b>{escape(place['name'])}</b>\n"
            f"📍 {escape(place['address'])}\n"
            + (f"⭐ {place['rating']}\n" if place["rating"] else "")
            + f'<a href="{place["map_link"]}">Перейти в карточку</a>'
        )
        if not await _send_with_photo(callback, place, caption):
            await callback.message.answer(
                caption, parse_mode="HTML", disable_web_page_preview=True
            )


async def _send_with_photo(callback, place, caption) -> bool:
    photo_url = place.get("photo_url")
    if not photo_url:
        return False
    try:
        async with aiohttp.ClientSession(
            headers={"User-Agent": "Mozilla/5.0"}
        ) as session:
            async with session.get(photo_url) as resp:
                if resp.status != 200:
                    return False
                data = await resp.read()
        if not data:
            return False
        await callback.message.answer_photo(
            photo=BufferedInputFile(data, filename="place.jpg"),
            caption=caption,
            parse_mode="HTML",
        )
        return True
    except Exception:
        return False