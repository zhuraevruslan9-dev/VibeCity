import aiohttp
from config import YANDEX_API_KEY

YANDEX_SEARCH_URL = "https://search-maps.yandex.ru/v1/"

CATEGORY_MAP = {
    "cafes": "кафе ресторан",
    "entertainment": "развлечения кино театр",
    "parks": "парк сквер",
    "games": "игры квесты боулинг",
    "attractions": "достопримечательности музей памятник",
    "shops": "магазин торговый центр"
}

async def search_places(category_key: str, city: str, limit: int = 5) -> list:
    """Ищет места через Яндекс API"""
    if not YANDEX_API_KEY:
        return []
    
    query = CATEGORY_MAP.get(category_key, "")
    search_text = f"{query} {city}"
    
    params = {
        "text": search_text,
        "apikey": YANDEX_API_KEY,
        "type": "biz",
        "lang": "ru_RU",
        "results": str(limit),
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.get(YANDEX_SEARCH_URL, params=params) as response:
            if response.status != 200:
                return []
            data = await response.json()
    
    places = []
    for feature in data.get("features", []):
        props = feature.get("properties", {})
        meta = props.get("CompanyMetaData", {})
        geom = feature.get("geometry", {})
        
        name = meta.get("name", props.get("name", "Без названия"))
        address = meta.get("address", "Адрес не указан")
        rating = meta.get("rating", 0)
        coords = geom.get("coordinates", [])
        
        # Формируем ссылку на Яндекс Карты
        if coords:
            lon, lat = coords
            map_link = f"https://yandex.ru/maps/?ll={lon},{lat}&z=16"
        else:
            map_link = f"https://yandex.ru/maps/?text={name}+{city}"
        
        places.append({
            "name": name,
            "address": address,
            "rating": rating,
            "map_link": map_link,
        })
    
    return places