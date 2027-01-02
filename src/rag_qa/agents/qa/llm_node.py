from typing import cast

from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    SystemMessage,
    message_chunk_to_message,
)
from langgraph.graph import MessagesState
from pydantic import BaseModel, ConfigDict

from rag_qa.agents.qa.tools import tool_list
from rag_qa.infra.model_clients import llm
from rag_qa.prompts import QA_SYSTEM_PROMPT


class QAAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answer: str
    citations: list[str]


qa_model = llm.bind_tools(
    tool_list,
    **ProviderStrategy(QAAnswer, strict=True).to_model_kwargs(),
)


async def llm_node(state: MessagesState) -> MessagesState:
    messages = [SystemMessage(content=QA_SYSTEM_PROMPT), *state["messages"]]

    reply: AIMessageChunk | None = None
    async for part in qa_model.astream(messages):
        chunk = cast(AIMessageChunk, part)
        reply = chunk if reply is None else reply + chunk

    if reply is None:
        raise RuntimeError("问答模型未返回消息")
    message = cast(AIMessage, message_chunk_to_message(reply))
    return {"messages": [message]}
