
from typing import TypedDict

from ai.llm.llm_service import chat_with_restaurant_agent
from dl.sentiment.sentiment_service import analyze_sentiment

from langgraph.graph import StateGraph, START, END

# Shared data passed between graph nodes
class FoodState(TypedDict):
    user_message: str
    task_type: str
    result: str
    chat_history: list[dict]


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
        state["user_message"],
        state["chat_history"]
    )
    return {"result": result}


# Node 3: Sentiment analysis
def sentiment_node(state: FoodState):
    result = analyze_sentiment(
        state["user_message"]
    )

    return {"result": result["sentiment"]}




# Decide which node should execute
def route_request(state: FoodState):
    if state["task_type"] == "sentiment":
        return "sentiment"

    return "restaurant"


# Create the graph
builder = StateGraph(FoodState)

# Register nodes
builder.add_node("classifier", classify_request)
builder.add_node("restaurant", restaurant_node)
builder.add_node("sentiment", sentiment_node)

# Connect the nodes
builder.add_edge(START, "classifier")

builder.add_conditional_edges(
    "classifier",
    route_request,
    {
        "restaurant": "restaurant",
        "sentiment": "sentiment"
    }
)

builder.add_edge("restaurant", END)
builder.add_edge("sentiment", END)

# Compile the graph
food_graph = builder.compile()


# Function to run the workflow
def run_food_agent(
    user_message: str,
    chat_history: list[dict] | None = None
):
    result = food_graph.invoke({
        "user_message": user_message,
        "task_type": "",
        "result": "",
        "chat_history": chat_history or []
    })

    return result["result"]
