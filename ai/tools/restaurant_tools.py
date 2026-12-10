from pathlib import Path
import pandas as pd
from langchain_core.tools import tool
from backend.app.services.menu_service import search_menu_items

DATA_PATH=Path(__file__).resolve().parents[2]/"data"/"processed"/"coimbatore_restaurants.csv"

def _load_restaurants():
    return pd.read_csv(DATA_PATH) if DATA_PATH.exists() else pd.DataFrame(columns=["name","cuisine"])

@tool
def search_restaurants(cuisine: str = "") -> list[dict]:
    """Find Coimbatore restaurants by cuisine using the project's OpenStreetMap snapshot."""
    results=_load_restaurants()
    if cuisine:
        normalized=results["cuisine"].fillna("").astype(str).str.lower().str.replace(r"[_;/ -]"," ",regex=True)
        results=results[normalized.str.contains(cuisine.lower(),na=False,regex=False)]
    return results[["name","cuisine"]].head(10).fillna("").to_dict("records")

@tool
def search_food_menu(query: str = "", city: str = "coimbatore", max_price: int = 500) -> list[dict]:
    """Search provider-listed menu items and prices; these may change."""
    return search_menu_items(query=query,city=city,max_price=max_price,limit=10)
