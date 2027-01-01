import asyncio
from functools import partial
from typing import BinaryIO

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai.chat_models.base import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from markitdown import MarkItDown, StreamInfo

from rag_qa.prompts import MARKDOWN_RESTORE_PROMPT
from rag_qa.rag.tokenizer import count_tokens


class MarkdownProcessor:
    def __init__(self, ocr_model: ChatOpenAI, structure_model: ChatOpenAI) -> None:
        self.structure_model: ChatOpenAI = structure_model
        self.parser: MarkItDown = MarkItDown(
            enable_plugins=True, llm_client=ocr_model.root_client, llm_model=ocr_model.model_name
        )

        self.splitter: RecursiveCharacterTextSplitter = RecursiveCharacterTextSplitter(
            chunk_size=16_000,
            chunk_overlap=0,
            separators=["\n\n", "\n"],
            keep_separator="end",
            strip_whitespace=False,
            length_function=partial(count_tokens, model=structure_model.model_name),
        )

    async def process(self, file_ext: str, file: BinaryIO) -> str:
        raw_markdown = await asyncio.to_thread(self._to_markdown, file_ext, file)
        return await self._structure_markdown(raw_markdown)

    def _to_markdown(self, file_ext: str, file: BinaryIO) -> str:
        # TODO: 超大文件按格式分批转换，逐段输出 Markdown。
        if file_ext == ".md":
            return file.read().decode("utf-8-sig")
        return self.parser.convert_stream(
            file, stream_info=StreamInfo(extension=file_ext or None)
        ).markdown

    async def _structure_markdown(self, raw_markdown: str) -> str:
        markdown = raw_markdown.replace("\r\n", "\n").replace("\r", "\n")
        parts = await asyncio.to_thread(self.splitter.split_text, markdown)
        instruction = SystemMessage(content=MARKDOWN_RESTORE_PROMPT)
        structured_parts: list[str] = []
        for part in parts:
            if not part.strip():
                continue
            messages = [instruction, HumanMessage(content=part)]
            reply = await self.structure_model.ainvoke(messages)
            structured_parts.append(reply.text.strip("\n"))
        return "\n".join(structured_parts)
