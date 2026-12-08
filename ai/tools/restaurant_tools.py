
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool
from backend.app.services.menu_service import search_menu_items

DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "coimbatore_restaurants.csv"
)

restaurants_df = pd.read_csv(DATA_PATH)

print(restaurants_df["cuisine"].dropna().unique())


@tool
def search_restaurants(cuisine: str = "") -> list[dict]:
    """Find restaurants by cuisine."""

    results = restaurants_df.copy()

    if cuisine:
        # Normalize the user's search
        search_term = cuisine.lower().replace("_", " ").replace("-", " ")

        # Normalize cuisine values in the CSV
        normalized_cuisine = (
            results["cuisine"]
            .fillna("")
            .str.lower()
            .str.replace(r"[_\-;/]", " ", regex=True)
        )

        results = results[
            normalized_cuisine.str.contains(search_term, na=False)
        ]

    return results[["name", "cuisine"]].head(10).to_dict(orient="records")

@tool
def search_food_menu(
    query: str = "",
    city: str = "coimbatore",
    max_price: int = 500
) -> list[dict]:
    """Search individual food items by name, city, and maximum price."""

    return search_menu_items(
        query=query,
        city=city,
        max_price=max_price,
        limit=10
    )