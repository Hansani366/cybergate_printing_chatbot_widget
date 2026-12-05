"""The order taking agent as a LangGraph graph.

    START -> agent -> tools -> agent -> ... -> END

- agent: Gemini with the function tools. Its system prompt holds the order
  state that the code keeps (orders.describe). It is built again on each step.
  So the model always sees the saved details and never has to remember them.
- tools: runs the tools of tools.py. Cards for the widget go into the event list.

The graph has no checkpointer. The messages table is the chat store. The graph
gets the last HISTORY_LIMIT messages as text and the order state. This keeps
each call small and cheap (R-07).
"""

import json
from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from . import config, orders, prompts
from .db import SessionLocal
from .models import Chat
from .tools import TOOLS

_model: BaseChatModel | None = None


def set_model(model: BaseChatModel | None) -> None:
    """Tests swap in a fake model."""
    global _model
    _model = model
    get_graph.cache_clear()


def get_model() -> BaseChatModel:
    global _model
    if _model is None:
        from langchain_google_genai import ChatGoogleGenerativeAI

        _model = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL,
            google_api_key=config.GOOGLE_API_KEY or None,
            temperature=0.2,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            timeout=config.LLM_TIMEOUT_S,
            max_retries=1,
            thinking_level="minimal",  # least thinking: faster first words (NFR-005) and lower cost. Gemini 3 models refuse thinking_budget=0
        )
    return _model


def text_of(message) -> str:
    content = message.content if hasattr(message, "content") else message
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") if isinstance(part, dict) else str(part) for part in content)


def state_json(chat_id: int) -> str:
    with SessionLocal() as db:
        chat = db.get(Chat, chat_id)
        return json.dumps(orders.describe(db, chat), ensure_ascii=False, default=str)


async def agent_node(state: MessagesState, config: RunnableConfig) -> dict:
    chat_id = config["configurable"]["chat_id"]
    system = SystemMessage(prompts.system_prompt(state_json(chat_id)))
    model = get_model().bind_tools(TOOLS)
    reply = await model.ainvoke([system, *state["messages"]], config)
    return {"messages": [reply]}


@lru_cache(maxsize=1)
def get_graph():
    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(TOOLS, handle_tool_errors=True))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


def to_history(rows: list[tuple[str, str]]) -> list[BaseMessage]:
    out: list[BaseMessage] = []
    for sender, text in rows:
        if not text:
            continue
        out.append(HumanMessage(text) if sender == "customer" else AIMessage(text))
    return out
