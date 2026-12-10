from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_three_platform_demo_prices(monkeypatch):
    monkeypatch.setenv("DEMO_SWIGGY_PRICE", "180")
    monkeypatch.setenv("DEMO_ZOMATO_PRICE", "195")
    monkeypatch.setenv("DEMO_OTHER_PLATFORM_PRICE", "170")
    response = client.post("/prices/compare", json={
        "item_name": "Chicken biryani",
        "restaurant_name": "Selected Restaurant",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["price_type"] == "DEMO"
    assert len(data["platforms"]) == 3
    assert data["cheapest_platform"] == "Other app (demo)"
    assert data["cheapest_price_inr"] == 170
    assert data["difference_inr"] == 25
    assert all(item["ordering_url"] is None for item in data["platforms"])
