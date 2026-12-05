
from langchain_ollama import ChatOllama
from ai.tools.restaurant_tools import search_restaurants
from langchain.agents import create_agent


# Connect to the local Ollama model
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def generate_response(user_message: str):
    response = llm.invoke(user_message)

    return response.content



def get_restaurant_agent():
    tools = [search_restaurants]

    agent_llm = llm.bind_tools(tools)

    return agent_llm, tools



def create_restaurant_agent():
    tools = [search_restaurants]

    agent = create_agent(
        model=llm,
        tools=tools
    )

    return agent



def chat_with_restaurant_agent(
    user_message: str,
    chat_history: list[dict] | None = None
):
    agent = create_restaurant_agent()

    messages = chat_history or []

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = agent.invoke({
        "messages": messages
    })

    return response["messages"][-1].content

