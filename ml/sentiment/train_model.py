
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

# Load dataset
DATA_PATH = Path("data/raw/restaurant_reviews/yelp_labelled.txt")

df = pd.read_csv(
    DATA_PATH,
    sep="\t",
    header=None,
    names=["review", "sentiment"]
)

# Remove duplicate reviews
df = df.drop_duplicates(subset=["review"]).reset_index(drop=True)

# Separate input and output
X = df["review"]
y = df["sentiment"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Build the ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(max_iter=1000))
])

# Train
model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save trained model
MODEL_PATH = Path("ml/sentiment/sentiment_model.joblib")
joblib.dump(model, MODEL_PATH)

print(f"\nModel saved to: {MODEL_PATH}")
