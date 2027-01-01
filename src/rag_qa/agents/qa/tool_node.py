import json
from typing import cast

from langchain_core.messages import AIMessage, AnyMessage, ToolMessage
from langgraph.graph import MessagesState

from rag_qa.agents.qa.tools import tool_list


tools_by_name = {tool.name: tool for tool in tool_list}


async def tool_node(state: MessagesState) -> MessagesState:
    message = cast(AIMessage, state["messages"][-1])
    results: list[AnyMessage] = []
    for call in message.tool_calls:
        tool = tools_by_name[call["name"]]
        result = await tool.ainvoke(call["args"])
        results.append(
            ToolMessage(content=json.dumps(result, ensure_ascii=False), tool_call_id=call["id"])
        )
    return {"messages": results}
