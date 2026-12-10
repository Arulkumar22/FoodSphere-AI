
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import main

client = TestClient(app)


def test_review_api(monkeypatch):
    # Mock the sentiment model
    monkeypatch.setattr(
        main,
        "analyze_sentiment",
        lambda text: {
            "sentiment": "Positive",
            "confidence": 0.95
        }
    )

    # Mock database operations
    saved_reviews = []

    def mock_save_review(
        restaurant_name,
        review_text,
        sentiment,
        confidence
    ):
        saved_reviews.append({
            "id": 1,
            "restaurant_name": restaurant_name,
            "review_text": review_text,
            "sentiment": sentiment,
            "confidence": confidence
        })
        return 1

    def mock_get_reviews(restaurant_name):
        return [
            review for review in saved_reviews
            if review["restaurant_name"] == restaurant_name
        ]

    monkeypatch.setattr(main, "save_review", mock_save_review)
    monkeypatch.setattr(main, "get_reviews", mock_get_reviews)

    # Test POST /reviews
    post_response = client.post(
        "/reviews",
        json={
            "restaurant_name": "Test Restaurant",
            "review_text": "The food was delicious."
        }
    )

    assert post_response.status_code == 200
    assert post_response.json()["sentiment"] == "Positive"

    # Test GET /reviews
    get_response = client.get(
        "/reviews",
        params={"restaurant_name": "Test Restaurant"}
    )

    assert get_response.status_code == 200
    assert get_response.json()["total_reviews"] == 1
    assert get_response.json()["reviews"][0]["review_text"] == (
        "The food was delicious."
    )



def test_chat_api(monkeypatch):
    # Mock the LangGraph agent response
    def mock_agent(
        user_message,
        chat_history=None
    ):
        return {
            "answer": "I found some restaurants for you.",
            "confidence": 0.95,
            "tool_results": []
        }

    monkeypatch.setattr(
        main,
        "run_food_agent_structured",
        mock_agent
    )

    response = client.post(
        "/chat",
        json={
            "message": "Find Indian restaurants",
            "chat_history": []
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user_message"] == "Find Indian restaurants"
    assert data["ai_response"] == "I found some restaurants for you."
    assert data["confidence"] == 0.95
    assert data["tool_results"] == []


def test_compare_accepts_one_to_five_restaurants(monkeypatch):
    records = [
        {"name": f"Restaurant {i}", "cuisine": "Indian", "amenity": "restaurant",
         "latitude": 11.0 + i / 100, "longitude": 76.9 + i / 100}
        for i in range(1, 6)
    ]
    monkeypatch.setattr(main, "_discover", lambda city: (records, "test dataset"))

    for count in (1, 2, 3, 4, 5):
        response = client.post("/restaurants/compare", json={
            "restaurant_names": [f"Restaurant {i}" for i in range(1, count + 1)]
        })
        assert response.status_code == 200
        assert response.json()["requested"] == count
        assert response.json()["matched"] == count

    too_many = client.post("/restaurants/compare", json={
        "restaurant_names": [f"Restaurant {i}" for i in range(1, 7)]
    })
    assert too_many.status_code == 422


def test_chat_workflow_uses_recent_user_context(monkeypatch):
    captured = {}
    def fake_parse(query):
        captured["query"] = query
        return {"dish": None, "budget": None, "cuisine": None}
    monkeypatch.setattr(main, "_parse_query", fake_parse)
    monkeypatch.setattr(main, "_discover", lambda city: ([], "test dataset"))

    main._run_food_workflow(
        "show nearby options",
        [{"role": "user", "content": "Find chicken biryani under 250"}],
    )

    assert "chicken biryani" in captured["query"].lower()
    assert "show nearby options" in captured["query"].lower()
