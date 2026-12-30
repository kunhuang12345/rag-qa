from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph


async def build_qa_graph(
    checkpointer: BaseCheckpointSaver[str],
) -> CompiledStateGraph[MessagesState, None, MessagesState, MessagesState]:
    builder = StateGraph(MessagesState)
    _ = builder.add_edge(start_key=START, end_key=END)
    return builder.compile(checkpointer=checkpointer)
