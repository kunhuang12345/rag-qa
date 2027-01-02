

import pytest
import asyncio

from email.policy import strict

from langchain.agents.structured_output import ProviderStrategy
from langchain.tools import tool
from langchain_core import documents
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from pydantic import BaseModel
from rag_qa.agents.qa.graph import build_qa_graph

from rag_qa.infra.checkpointer import close_checkpointer, init_checkpointer
from rag_qa.infra.model_clients import embeddings, llm, reranker


class AnwserInfo(BaseModel):
    answer: str
    source: str 



def test_structured_response():

    model = llm.bind(
        reasoning={"effort":"high"}
    )
    
    chunks = model.invoke(
        input=[
            HumanMessage(content="计算5+5然后告诉我结果")
            ]
    )
    print("\n")
    print(chunks)

    stream_chunks = model.invoke(
    input=[
            HumanMessage(content="计算5+5然后告诉我结果")
            ]
    )

    # for stream_chunk in stream_chunks:
    #     print(stream_chunk)
        # if stream_chunk.text:
        #     print(stream_chunk.text, end="", flush=True)

def test_agent_structured_response():

    @tool(description="计算两数之和")
    def add(a: int, b: int)-> int:
        return a+b

    agent = create_agent(
        model=llm,
        response_format=ProviderStrategy(AnwserInfo, strict=True),
        tools=[add]
    )

    chunks = agent.invoke(
        {"messages": [HumanMessage(content="使用 add 工具为我计算5+5")]},
        # stream_mode="messages",
        version="v2"
    )
    print(chunks)

    # for chunk in chunks:
    #     print(chunk, flush=True)

def test_stream_mode_values():

    @tool(description="计算两数之和")
    def add(a: int, b: int)-> int:
        return a+b

    agent = create_agent(
        model=llm,
        response_format=ProviderStrategy(AnwserInfo, strict=True),
        tools=[add]
    )

    chunks = agent.stream(
        {"messages": [HumanMessage(content="使用 add 工具为我计算5+5")]},
        stream_mode="values",
        version="v2"
    )
    print(chunks)

    for chunk in chunks:
        print(chunk, flush=True)

@pytest.fixture
def anyio_backend():
    return "asyncio", {"loop_factory": asyncio.SelectorEventLoop}


@pytest.mark.anyio
async def test_get_checkpoint():
    
    try:
        thread_id="716c79d6-94f5-4045-8be8-f9a5677b1c0e"
        qa_graph=await build_qa_graph(await init_checkpointer())
        snapshot = await qa_graph.aget_state({"configurable": {"thread_id": str(thread_id)}})
        messages = snapshot.values.get("messages", [])
        assert messages, f"会话 {thread_id} 的快照里没有消息"
        for message in messages:
            print(message, flush=True)
    finally:
        await close_checkpointer()