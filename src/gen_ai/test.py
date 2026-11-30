
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()

llm = ChatGroq(
    model_name='openai/gpt-oss-120b',
    temperature=0.7
)

messages = [
    SystemMessage(content="You are a helpful assistant.")
]

while True:
    user = input("Enter your questions: ")

    if user.lower() in ["exit", "quit"]:
        break

    messages.append(HumanMessage(content=user))

    response = llm.invoke(messages)

    messages.append(AIMessage(content=response.content))

    print("AI:", response.content)

print(messages)
