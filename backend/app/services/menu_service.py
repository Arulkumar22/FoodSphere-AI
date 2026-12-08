
import requests

MENU_API_URL = "https://indiarestros.com/api/v1/dishes"


def search_menu_items(
    query: str = "",
    city: str = "coimbatore",
    max_price: int | None = None,
    limit: int = 20
):
    params = {
        "city": city,
        "limit": limit
    }

    if query:
        params["q"] = query

    if max_price is not None:
        params["max_price"] = max_price

    response = requests.get(
        MENU_API_URL,
        params=params,
        headers={"User-Agent": "FoodSphere-AI/1.0"},
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    return data.get("results", [])
