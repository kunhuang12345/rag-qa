


from email.policy import strict

from langchain.agents.structured_output import ProviderStrategy
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from pydantic import BaseModel

from rag_qa.infra.model_clients import llm, reranker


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
    # for chunk in chunks:
    #     print(chunk)
        # if chunk.text:
        #     print(chunk.text, end="", flush=True)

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

def test_retrieval():
    from langchain_core.documents.compressor import BaseDocumentCompressor