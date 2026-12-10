from pathlib import Path
import joblib
PROJECT_ROOT=Path(__file__).resolve().parents[2]
MODEL_PATH=PROJECT_ROOT/"ml"/"sentiment"/"sentiment_model.joblib"
_model=None
def _load_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists(): raise RuntimeError("Trained sentiment model is missing.")
        _model=joblib.load(MODEL_PATH)
    return _model
def analyze_sentiment(feedback):
    model=_load_model()
    prediction=int(model.predict([feedback])[0])
    probabilities=model.predict_proba([feedback])[0]
    return {"feedback":feedback,"sentiment":"Positive" if prediction==1 else "Negative",
        "confidence":round(float(max(probabilities)),4),
        "model_source":"Trained TF-IDF + Logistic Regression model"}
