
from langchain_ollama import ChatOllama

# Connect to the local Ollama model
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def generate_response(user_message: str):
    response = llm.invoke(user_message)

    return response.content
