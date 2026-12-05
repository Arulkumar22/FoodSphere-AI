
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query

from ml.recommendation.recommendation_service import recommend_restaurants  

from backend.app.services.restaurant_service import compare_restaurants

from dl.sentiment.sentiment_service import analyze_sentiment
from ai.llm.llm_service import chat_with_restaurant_agent
from ai.agents.food_agent_graph import run_food_agent
from pydantic import BaseModel,Field
from ai.agents.food_agent_graph import run_food_agent
from typing import Literal
from fastapi import HTTPException



class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=1000
    )


class ChatRequest(BaseModel):
    message: str = Field(
    min_length=1,
    max_length=1000
    )
    chat_history: list[ChatMessage] = Field(
        default_factory=list
    )

app = FastAPI(
    title="FoodSphere AI",
    description="Food discovery and recommendation platform",
    version="1.0.0"
)

DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "coimbatore_restaurants.csv"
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
    name: str | None = Query(default=None, min_length=1, max_length=100),
    cuisine: str | None = Query(default=None, min_length=1, max_length=50),
    max_budget: int | None = Query(default=None, ge=1, le=10000)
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
        results = results[
            results["demo_avg_price_inr"] <= max_budget
        ]

    return {
        "total_results": len(results),
        "restaurants": results.fillna("").to_dict(
            orient="records"
        )
    }


@app.get("/restaurants/compare")
def compare(
    names: str = Query(
        min_length=3,
        max_length=500
    )
):
    restaurant_names = [
        name.strip()
        for name in names.split(",")
        if name.strip()
    ]

    if len(restaurant_names) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least two restaurant names."
        )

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
    preferred_cuisine: str = Query(
        default="",
        max_length=50
    ),
    max_budget: int = Query(
        default=300,
        ge=1,
        le=10000
    ),
    top_n: int = Query(
        default=5,
        ge=1,
        le=10
    )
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
def get_sentiment(
    feedback: str = Query(
        min_length=3,
        max_length=2000
    )
):
    result = analyze_sentiment(feedback)

    return result


@app.post("/chat")
def restaurant_chat(request: ChatRequest):
    try:
        response = run_food_agent(
            user_message=request.message,
            chat_history=[
                message.model_dump()
                for message in request.chat_history
            ]
        )

        return {
            "user_message": request.message,
            "ai_response": response
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your message."
        ) from error