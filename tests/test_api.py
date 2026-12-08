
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
