
from backend.app.services import review_service


def test_save_and_get_review(tmp_path, monkeypatch):
    # Use a temporary database for testing
    test_db = tmp_path / "test_foodsphere.db"

    monkeypatch.setattr(review_service, "DB_PATH", test_db)

    # Create the reviews table
    review_service.create_review_table()

    # Save a sample review
    review_id = review_service.save_review(
        restaurant_name="Test Restaurant",
        review_text="The food was delicious.",
        sentiment="Positive",
        confidence=0.95
    )

    # Retrieve the saved review
    reviews = review_service.get_reviews("Test Restaurant")

    # Verify the results
    assert review_id == 1
    assert len(reviews) == 1
    assert reviews[0]["restaurant_name"] == "Test Restaurant"
    assert reviews[0]["review_text"] == "The food was delicious."
    assert reviews[0]["sentiment"] == "Positive"
    assert reviews[0]["confidence"] == 0.95
