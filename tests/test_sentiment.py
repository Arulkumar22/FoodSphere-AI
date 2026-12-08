
from dl.sentiment.sentiment_service import analyze_sentiment


def test_sentiment_output():
    result = analyze_sentiment("The food was delicious.")

    assert "sentiment" in result
    assert "confidence" in result
    assert result["sentiment"] in ["Positive", "Negative"]
    assert 0 <= result["confidence"] <= 1
