import aiohttp

from config import YANDEX_API_KEY

YANDEX_SEARCH_URL = "https://search-maps.yandex.ru/v1/"

CATEGORY_MAP = {
    "cafes": "кафе ресторан",
    "entertainment": "развлечения кино театр",
    "parks": "парк сквер",
    "games": "игры квесты боулинг",
    "attractions": "достопримечательности музей памятник",
    "shops": "магазин торговый центр",
}


async def search_places(category_key: str, city: str, limit: int = 5) -> list:
    if not YANDEX_API_KEY:
        return []

    query = CATEGORY_MAP.get(category_key, "")
    params = {
        "text": f"{query} {city}",
        "apikey": YANDEX_API_KEY,
        "type": "biz",
        "lang": "ru_RU",
        "results": str(limit),
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(YANDEX_SEARCH_URL, params=params) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()

    places = []
    for feature in data.get("features", []):
        props = feature.get("properties", {})
        meta = props.get("CompanyMetaData", {})

        name = meta.get("name") or props.get("name", "Без названия")
        address = meta.get("address", "Адрес не указан")
        rating = meta.get("rating", 0)

        # ссылка именно на КАРТОЧКУ организации (отзывы, фото, маршрут)
        org_id = meta.get("id") or feature.get("id")
        if org_id:
            map_link = f"https://yandex.ru/maps/org/-/{org_id}/"
        else:
            map_link = f"https://yandex.ru/maps/?text={name} {city}"

        # первая фотка из Яндекса
        photo_url = None
        images = meta.get("images") or []
        if images:
            photo_url = images[0].get("thumbnail") or images[0].get("url")

        places.append({
            "name": name,
            "address": address,
            "rating": rating,
            "map_link": map_link,
            "photo_url": photo_url,
        })

    return places