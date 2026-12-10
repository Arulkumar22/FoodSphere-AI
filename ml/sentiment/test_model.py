
from pathlib import Path
import joblib

MODEL_PATH = Path("ml/sentiment/sentiment_model.joblib")
model = joblib.load(MODEL_PATH)

reviews = [
    "The food was delicious and the service was excellent.",
    "The food was terrible and the staff were very rude.",
    "The restaurant was okay, nothing special."
]

predictions = model.predict(reviews)

for review, prediction in zip(reviews, predictions):
    sentiment = "Positive" if prediction == 1 else "Negative"
    print(f"Review: {review}")
    print(f"Predicted sentiment: {sentiment}\n")
