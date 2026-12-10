import json
import os

def _get_llm():
    try:
        from langchain_ollama import ChatOllama
    except ImportError as exc:
        raise RuntimeError("Install langchain-ollama to enable the optional Ollama chat agent.") from exc
    return ChatOllama(
        model=os.getenv("OLLAMA_MODEL","llama3.2"),
        base_url=os.getenv("OLLAMA_BASE_URL","http://localhost:11434"),
        temperature=0
    )

def generate_response(user_message):
    return _get_llm().invoke(user_message).content

def get_restaurant_agent():
    from ai.tools.restaurant_tools import search_restaurants, search_food_menu
    llm=_get_llm()
    tools=[search_restaurants,search_food_menu]
    return llm.bind_tools(tools),tools

def create_restaurant_agent():
    from langchain.agents import create_agent
    from ai.tools.restaurant_tools import search_restaurants, search_food_menu
    return create_agent(
        model=_get_llm(),tools=[search_restaurants,search_food_menu],
        system_prompt=("You are FoodSphere AI. Always use search_restaurants for restaurant discovery "
                       "and search_food_menu for menu queries. Never invent restaurants, dishes or prices.")
    )

def chat_with_restaurant_agent_structured(user_message,chat_history=None):
    agent=create_restaurant_agent()
    messages=list(chat_history or [])+[{"role":"user","content":user_message}]
    response=agent.invoke({"messages":messages})
    tool_results=[]
    for message in response["messages"]:
        if getattr(message,"type",None)=="tool":
            content=message.content
            if isinstance(content,str):
                try: content=json.loads(content)
                except json.JSONDecodeError: pass
            tool_results.append({"tool_name":message.name,"data":content})
    return {"answer":response["messages"][-1].content,"tool_results":tool_results}

def chat_with_restaurant_agent(user_message,chat_history=None):
    return chat_with_restaurant_agent_structured(user_message,chat_history)["answer"]
