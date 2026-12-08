
from pathlib import Path
import joblib

# Locate the trained model
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "sentiment"
    / "sentiment_model.joblib"
)

# Load the model once when the service is imported
model = joblib.load(MODEL_PATH)


def analyze_sentiment(feedback: str):
    prediction = int(model.predict([feedback])[0])

    sentiment = "Positive" if prediction == 1 else "Negative"

    probabilities = model.predict_proba([feedback])[0]
    confidence = float(max(probabilities))

    return {
        "feedback": feedback,
        "sentiment": sentiment,
        "confidence": round(confidence, 4)
    }
