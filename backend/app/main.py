
from pathlib import Path

import pandas as pd
from fastapi import FastAPI

from ml.recommendation.recommendation_service import recommend_restaurants  

from backend.app.services.restaurant_service import compare_restaurants

from dl.sentiment.sentiment_service import analyze_sentiment
from ai.llm.llm_service import chat_with_restaurant_agent


app = FastAPI(
    title="FoodSphere AI",
    description="Food discovery and recommendation platform",
    version="1.0.0"
)

DATA_PATH = Path(
    r"E:\Resume_Project\FoodSphere-AI\data\processed\coimbatore_restaurants.csv"
)

restaurants_df = pd.read_csv(DATA_PATH)

# Synthetic prices for MVP testing (not actual restaurant prices)
demo_prices = [100, 150, 200, 250, 300, 350, 400, 500]

restaurants_df["demo_avg_price_inr"] = [
    demo_prices[i % len(demo_prices)]
    for i in range(len(restaurants_df))
]


@app.get("/")
def home():
    return {
        "message": "Welcome to FoodSphere AI",
        "status": "API is running"
    }


@app.get("/restaurants")
def get_restaurants(
    name: str | None = None,
    cuisine: str | None = None,
    max_budget: int | None = None
):
    results = restaurants_df.copy()

    if name:
        results = results[
            results["name"].str.contains(
                name, case=False, na=False
            )
        ]

    if cuisine:
        results = results[
            results["cuisine"].str.contains(
                cuisine, case=False, na=False
            )
        ]

    if max_budget is not None:
        results = results[results["demo_avg_price_inr"] <= max_budget]

    return {
        "total_results": len(results),
        "restaurants": results.fillna("").to_dict(
            orient="records"
        )
    }


@app.get("/restaurants/compare")
def compare(
    names: str
):
    restaurant_names = names.split(",")

    results = compare_restaurants(
        restaurants_df,
        restaurant_names
    )

    return {
        "total_results": len(results),
        "comparison": results
    }


@app.get("/restaurants/recommend")
def get_recommendations(
    preferred_cuisine: str = "",
    max_budget: int = 300,
    top_n: int = 5
):
    results = recommend_restaurants(
        restaurants_df,
        preferred_cuisine,
        max_budget,
        top_n
    )

    return {
        "total_recommendations": len(results),
        "recommendations": results
    }


@app.get("/sentiment/analyze")
def get_sentiment(feedback: str):
    result = analyze_sentiment(feedback)

    return result


@app.get("/chat")
def restaurant_chat(message: str):

    response = chat_with_restaurant_agent(message)

    return {
        "user_message": message,
        "ai_response": response
    }