from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

# Load environment variables
load_dotenv()

# Initialize Groq model
model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7
)

# Initialize conversation history
messages = [
    SystemMessage(
        content="You are a helpful personal AI assistant."
    )
]

# Chat loop
while True:

    user_input = input("User: ")

    # Exit condition
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat.")
        break

    # Add user message
    messages.append(
        HumanMessage(content=user_input)
    )

    # Get AI response
    response = model.invoke(messages)

    # Add AI response to conversation history
    messages.append(
        AIMessage(content=response.content)
    )

    # Display response
    print(f"AI: {response.content}")
