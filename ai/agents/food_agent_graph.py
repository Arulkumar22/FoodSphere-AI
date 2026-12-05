
from typing import TypedDict

from ai.llm.llm_service import chat_with_restaurant_agent
from dl.sentiment.sentiment_service import analyze_sentiment


# Shared data passed between graph nodes
class FoodState(TypedDict):
    user_message: str
    task_type: str
    result: str


# Node 1: Identify the user's request
def classify_request(state: FoodState):
    message = state["user_message"].lower()

    if any(word in message for word in [
        "feedback", "review", "sentiment"
    ]):
        task_type = "sentiment"
    else:
        task_type = "restaurant"

    return {"task_type": task_type}


# Node 2: Restaurant AI
def restaurant_node(state: FoodState):
    result = chat_with_restaurant_agent(
        state["user_message"]
    )

    return {"result": result}


# Node 3: Sentiment analysis
def sentiment_node(state: FoodState):
    result = analyze_sentiment(
        state["user_message"]
    )

    return {"result": result["sentiment"]}
