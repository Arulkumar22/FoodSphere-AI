def analyze_sentiment(feedback: str):
    positive_words = [
        "good", "great", "excellent", "delicious",
        "tasty", "amazing", "love", "friendly"
    ]

    negative_words = [
        "bad", "poor", "terrible", "worst",
        "bland", "cold", "slow", "hate"
    ]

    text = feedback.lower()

    positive_count = sum(
        word in text for word in positive_words
    )

    negative_count = sum(
        word in text for word in negative_words
    )

    if positive_count > negative_count:
        sentiment = "Positive"
    elif negative_count > positive_count:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return {
        "feedback": feedback,
        "sentiment": sentiment,
        "positive_count": positive_count,
        "negative_count": negative_count
    }