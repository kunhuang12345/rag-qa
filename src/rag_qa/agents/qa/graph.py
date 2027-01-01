from typing import TypedDict

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph

from rag_qa.modules.materials.dto import QAMaterial


class QAContext(TypedDict):
    materials: list[QAMaterial]


async def build_qa_graph(
    checkpointer: BaseCheckpointSaver[str],
) -> CompiledStateGraph[MessagesState, QAContext, MessagesState, MessagesState]:
    builder = StateGraph(MessagesState, context_schema=QAContext)
    _ = builder.add_edge(start_key=START, end_key=END)
    return builder.compile(checkpointer=checkpointer)
