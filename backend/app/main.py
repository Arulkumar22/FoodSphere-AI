
from pathlib import Path

import pandas as pd
import requests
from fastapi import FastAPI, HTTPException, Query



from backend.app.services.restaurant_service import compare_restaurants

from dl.sentiment.sentiment_service import analyze_sentiment

from ai.agents.food_agent_graph import run_food_agent_structured

from pydantic import BaseModel,Field
from typing import Literal
from fastapi import HTTPException
from backend.app.services.menu_service import search_menu_items
from backend.app.services.review_service import (
    save_review,
    get_reviews
)
from fastapi.middleware.cors import CORSMiddleware
from ml.recommendation.restaurant_recommender import (
    train_recommendation_model
)

from ml.recommendation.recommendation_service import (
    recommend_restaurants
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=10000
    )


class ChatRequest(BaseModel):
    message: str = Field(
    min_length=1,
    max_length=1000
    )
    chat_history: list[ChatMessage] = Field(
        default_factory=list
    )

class ReviewRequest(BaseModel):
    restaurant_name: str = Field(
        min_length=1,
        max_length=200
    )
    review_text: str = Field(
        min_length=3,
        max_length=2000
    )



app = FastAPI(
    title="FoodSphere AI",
    description="Food discovery and recommendation platform",
    version="1.0.0"
)

@app.post("/reviews")
def submit_review(request: ReviewRequest):
    try:
        # Analyse the review
        result = analyze_sentiment(request.review_text)

        # Save the review and its sentiment
        review_id = save_review(
            restaurant_name=request.restaurant_name,
            review_text=request.review_text,
            sentiment=result["sentiment"],
            confidence=result["confidence"]
        )

        return {
            "message": "Review submitted successfully",
            "review_id": review_id,
            "restaurant_name": request.restaurant_name,
            "sentiment": result["sentiment"],
            "confidence": result["confidence"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to save the review."
        ) from error


@app.get("/reviews")
def fetch_reviews(
    restaurant_name: str = Query(
        min_length=1,
        max_length=200
    )
):
    reviews = get_reviews(restaurant_name)

    return {
        "restaurant_name": restaurant_name,
        "total_reviews": len(reviews),
        "reviews": reviews
    }


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "coimbatore_restaurants.csv"
)

# Synthetic prices for MVP testing (not actual restaurant prices)
restaurants_df=pd.read_csv(DATA_PATH)

restaurants_df, similarity_matrix = train_recommendation_model(
    restaurants_df
)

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
    restaurant_name: str = Query(
        ...,
        min_length=1,
        max_length=100
    ),
    top_n: int = Query(
        default=5,
        ge=1,
        le=10
    )
):
    results = recommend_restaurants(
        restaurant_name=restaurant_name,
        restaurants_df=restaurants_df,
        similarity_matrix=similarity_matrix,
        top_n=top_n
    )

    return {
        "selected_restaurant": restaurant_name,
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
        response = run_food_agent_structured(
            user_message=request.message,
            chat_history=[
                message.model_dump()
                for message in request.chat_history
            ]
        )

        return {
            "user_message": request.message,
            "ai_response": response["answer"],
            "confidence": response.get("confidence"),
            "tool_results": response["tool_results"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your message."
        ) from error


@app.get("/menu")
def get_menu(
    query: str = "",
    city: str = "coimbatore",
    max_price: int | None = None,
    limit: int = 20
):
    try:
        items = search_menu_items(
            query=query,
            city=city,
            max_price=max_price,
            limit=limit
        )

        return {
            "total_results": len(items),
            "menu_items": items
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve menu data."
        ) from error

