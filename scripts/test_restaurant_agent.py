
from ai.llm.llm_service import chat_with_restaurant_agent

response = chat_with_restaurant_agent(
    "Find Indian restaurants under 300 rupees. "
    "Show me the restaurant names and prices."
)

print(response)
