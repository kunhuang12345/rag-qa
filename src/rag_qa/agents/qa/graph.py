from typing import Literal, cast

from langchain_core.messages import AIMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph

from rag_qa.agents.qa.context import QAContext
from rag_qa.agents.qa.llm_node import llm_node
from rag_qa.agents.qa.tool_node import tool_node


def route_after_llm(state: MessagesState) -> Literal["tool_node", END]:  # pyright: ignore[reportInvalidTypeForm]
    message = cast(AIMessage, state["messages"][-1])
    if message.tool_calls:
        return "tool_node"
    return END


async def build_qa_graph(
    checkpointer: BaseCheckpointSaver[str],
) -> CompiledStateGraph[MessagesState, QAContext, MessagesState, MessagesState]:
    builder = StateGraph(MessagesState, context_schema=QAContext)
    _ = builder.add_node("llm_node", llm_node)
    _ = builder.add_node("tool_node", tool_node)
    _ = builder.add_edge(START, "llm_node")
    _ = builder.add_conditional_edges("llm_node", route_after_llm)
    _ = builder.add_edge("tool_node", "llm_node")
    return builder.compile(checkpointer=checkpointer)
