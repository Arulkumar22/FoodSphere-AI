from backend.app.services.menu_service import search_menu_items

items = search_menu_items(
    query="masala dosa",
    city="coimbatore",
    max_price=200,
    limit=5
)

for item in items:
    print(
        item["name"],
        item["price"],
        item["r_name"]
    )