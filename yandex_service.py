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


def _normalize_photo(url):
    if not url:
        return None
    if url.startswith("//"):
        return "https:" + url
    return url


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
        org_id = meta.get("id") or feature.get("id")

        # ГОТОВАЯ ссылка на карточку от самого Яндекса — она точно откроет карточку
        map_link = meta.get("url")
        if not map_link:
            map_link = (
                f"https://yandex.ru/maps/org/-/{org_id}/"
                if org_id
                else f"https://yandex.ru/maps/?text={name} {city}"
            )

        photo_url = None
        images = meta.get("images") or []
        if images:
            photo_url = _normalize_photo(
                images[0].get("href") or images[0].get("url")
            )

        places.append({
            "name": name,
            "address": address,
            "rating": rating,
            "org_id": org_id,
            "map_link": map_link,
            "photo_url": photo_url,
        })

    return places