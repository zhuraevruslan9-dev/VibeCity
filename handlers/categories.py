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
    "shops": "Магазины"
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
        reply_markup=categories_keyboard()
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
    
    # Ищем места через Яндекс API
    places = await search_places(category_key, city, limit=5)
    
    if not places:
        await callback.message.answer(
            f"В категории «{category_name}» для города {city} ничего не найдено."
        )
        return
    
    # Формируем ответ со списком мест
    text = f"🏙 {category_name} в городе {city}:\n\n"
    
    for i, place in enumerate(places, 1):
        rating_str = f"⭐ {place['rating']}" if place['rating'] else ""
        text += f"{i}. {place['name']}\n"
        text += f"   📍 {place['address']}\n"
        if rating_str:
            text += f"   {rating_str}\n"
        text += f"   [Перейти]({place['map_link']})\n\n"
    
    await callback.message.answer(text, parse_mode="Markdown", disable_web_page_preview=True)