from langchain_core.tools import tool

from rag_qa.rag import qa_retrieval
from rag_qa.rag.retrieval import RetrievalResult


@tool(parse_docstring=True)
async def retrieve(
    query: str | None = None,
    *,
    expand_parent: bool = False,
    parent_chunk_ids: list[str] | None = None,
) -> list[RetrievalResult]:
    """检索资料片段及其出处，或读取已命中片段所在父块的完整正文。

    可围绕同一问题的不同维度选取检索词，分别调用本工具。
    每条结果包含 content、source 和 parent_chunk_id。需要更多上下文时，
    可用结果中的 parent_chunk_id 再次调用本工具展开父块。

    Args:
        query: 检索片段时必填，每次传入一个检索词或问题。展开父块时省略。
        expand_parent: 默认为 False，按 query 检索片段。设为 True 时按 ID 展开父块。
        parent_chunk_ids: 展开父块时必填。传入之前命中结果中的父块 ID 列表，至少一个。
    """
    return await qa_retrieval.retrieve(
        query=query, expand_parent=expand_parent, parent_chunk_ids=parent_chunk_ids
    )


tool_list = [retrieve]
