
import json

from langchain_ollama import ChatOllama
from langchain.agents import create_agent

from ai.tools.restaurant_tools import (
    search_restaurants,
    search_food_menu
)


# Connect to the local Ollama model
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def generate_response(user_message: str):
    response = llm.invoke(user_message)
    return response.content


def get_restaurant_agent():
    tools = [search_restaurants, search_food_menu]
    agent_llm = llm.bind_tools(tools)
    return agent_llm, tools


def create_restaurant_agent():
    tools = [search_restaurants, search_food_menu]

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are FoodSphere AI, a food discovery assistant.

        Rules:
        1. When users ask to find or discover restaurants,
           ALWAYS use the search_restaurants tool.
        2. When users ask to find food items or menu prices,
           ALWAYS use the search_food_menu tool.
        3. Never invent restaurant names, food items, or prices.
        4. Explain the results clearly using the tool output.
        """
    )

    return agent


def chat_with_restaurant_agent_structured(
    user_message: str,
    chat_history: list[dict] | None = None
):
    agent = create_restaurant_agent()

    # Copy history so the original list is not modified
    messages = list(chat_history or [])

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = agent.invoke({
        "messages": messages
    })

    tool_results = []

    for message in response["messages"]:
        if message.type == "tool":
            content = message.content

            # Convert JSON tool output into Python data
            if isinstance(content, str):
                try:
                    content = json.loads(content)
                except json.JSONDecodeError:
                    pass

            tool_results.append({
                "tool_name": message.name,
                "data": content
            })

    return {
        "answer": response["messages"][-1].content,
        "tool_results": tool_results
    }


# Keep the existing function compatible with LangGraph
def chat_with_restaurant_agent(
    user_message: str,
    chat_history: list[dict] | None = None
):
    result = chat_with_restaurant_agent_structured(
        user_message,
        chat_history
    )

    return result["answer"]
