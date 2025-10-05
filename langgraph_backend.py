from langgraph.graph import StateGraph,START,END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_huggingface import HuggingFaceEndpoint
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import os
from openai import OpenAI
import sqlite3

load_dotenv()


HF_TOKEN = os.environ.get("HUGGINGFACEHUB_API_TOKEN")

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

from langchain_core.messages import AIMessage 

def chat_node(state: ChatState):
    messages = state["messages"]

    try:
        hf_messages = [
            {"role": "user" if m.type == "human" else "assistant", "content": m.content}
            for m in messages
        ]

        completion = client.chat.completions.create(
           model="openai/gpt-oss-20b",
            messages=hf_messages,
            stream=True
        )

        text = ""
        for chunk in completion:
            if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                text += chunk.choices[0].delta.content

    except Exception as e:
        text = f"(Error: {str(e)})"

    return {"messages": [AIMessage(content=text)]}


conn = sqlite3.connect(database = 'chatbot.db',check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_thread = set()
    for checkpoint in checkpointer.list(None):
        all_thread.add(checkpoint.config["configurable"]['thread_id'])
        return list(all_thread)


