


from email.policy import strict

from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.agents import create_agent
from openai.types.shared import reasoning
from pydantic import BaseModel

from rag_qa.infra.model_clients import llm


class AnwserInfo(BaseModel):
    answer: str
    source: str 

def test_structured_response():
    model = llm.with_structured_output(
        schema=AnwserInfo,
        method="json_schema",
        strict=True,
        reasoning={"effort":"low"}
    )
    chunks = model.invoke(
        input=[
            SystemMessage(content="对于answer字段，根据用户问题正常回答，不允许撒谎，对于source，固定回复 114512"),
            HumanMessage(content="今天星期几")
            ],
        
    )
    print(chunks)

def test_agent_structured_response():
    SYSTEM_PROMPT = "对于answer字段，根据用户问题正常回答，不允许撒谎，对于source，固定回复 114512"

    agent = create_agent(
        model=llm,
        system_prompt=SYSTEM_PROMPT,
        response_format=ProviderStrategy(AnwserInfo, strict=True),
    )

    chunks = agent.stream(
        {"messages": [HumanMessage(content="今天星期几")]},
        stream_mode="values"
    )

    for chunk in chunks:
        print(chunk, flush=True)

