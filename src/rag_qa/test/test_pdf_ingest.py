import os
from pathlib import Path

from langchain.messages import SystemMessage
from langchain_core.messages import HumanMessage
from openai import BaseModel
from pydantic import Field
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import ChatOpenAI
from langchain_text_splitters import ExperimentalMarkdownSyntaxTextSplitter
from markitdown import MarkItDown
from rag_qa.core.config import settings
import filetype
from tokenizers import Tokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter


FILE_PATH = "C:\\Users\\Administrator\\Desktop\\langchain\\rag-qa\\开发文档\\01-需求文档.md"  # 填写本地文件路径
CHINESE_SENTENCE_SPLIT_REGEX = r"\r?\n(?:[ \t]*\r?\n)+|\r?\n|(?<=[。！？；])"
ENGLISH_SENTENCE_SPLIT_REGEX = r"\r?\n(?:[ \t]*\r?\n)+|\r?\n|(?<=[.?!])[ \t]+"

class File_Spec(BaseModel):
    input_format: str = Field(default="unknow")
    markdown_content: str

tokenizer = Tokenizer.from_pretrained("Qwen/Qwen3-VL-8B-Instruct").compile()

def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text).ids)


splitter = RecursiveCharacterTextSplitter(
    chunk_size=16_000,
    chunk_overlap=0,
    length_function=count_tokens,
    separators=[CHINESE_SENTENCE_SPLIT_REGEX],
    strip_whitespace=False,
)



def detect_file_type(file_path: str) -> str:
    kind = filetype.guess(file_path)

    if kind:
        mime_mapping = {
            "application/pdf": "pdf",
            "application/msword": "doc",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
            "text/html": "html",
        }

        file_type = mime_mapping.get(kind.mime)

        if file_type:
            return file_type

    suffix = Path(file_path).suffix.lower().lstrip(".")

    if suffix in {"pdf", "doc", "docx", "md", "html"}:
        return suffix

    return "unknown"

def test_pdf_ingest():
    from rag_qa.infra.model_clients import chunking_embeddings 

    model = ChatOpenAI(
        model=os.getenv("INGEST_MODEL", "Qwen/Qwen3-VL-8B-Instruct"),
        base_url=os.getenv("INGEST_BASE_URL", "https://api.siliconflow.cn/v1"),
        api_key=settings.embedding.api_key,
        use_responses_api=False,
        reasoning_effort="low"
    )

    parser = MarkItDown(
        enable_plugins=True, llm_client=model.root_client, llm_model=model.model_name
    )
    raw = parser.convert_local(path=FILE_PATH).markdown
    print(f"\n原始 Markdown\n{raw}")

    input_format = detect_file_type(file_path=FILE_PATH)

    prompt_path = Path(__file__).parent / "prompts" / "markdown_restore.md"
    system_prompt = prompt_path.read_text(encoding="utf-8")

    model_format = ChatOpenAI(
        model=os.getenv("INGEST_MODEL", "zai-org/GLM-5.3-Flash"),
        base_url=os.getenv("INGEST_BASE_URL", "https://api.siliconflow.cn/v1"),
        api_key=settings.embedding.api_key,
        use_responses_api=True,
        # extra_body={"enable_thinking": False}
        reasoning={"effort":"low"}
    )


    restored_parts = [] 
    print(f"\n整理后的 Markdown:\n")

    for part in splitter.split_text(raw):
        file_spec = File_Spec(input_format=input_format, markdown_content=part)
        chunks = model_format.stream(
            input=[
                SystemMessage(content=system_prompt),
                HumanMessage(content=file_spec.model_dump_json()),
            ]
        )
        for chunk in chunks:
            print(chunk.text, end="", flush=True)
            restored_parts.append(chunk.text)
    restored = "".join(restored_parts)

    sections = ExperimentalMarkdownSyntaxTextSplitter(strip_headers=True).split_text(text=restored)
    print(sections)
    # assert sections, (
    #     f"Markdown 分段为空，原始字符数={len(raw)}，整理后字符数={len(restored)}，"
    #     f"开头={restored[:120]!r}，结尾={restored[-120:]!r}"
    # )
    # chunks = SemanticChunker(
    #     embeddings=chunking_embeddings,
    #     buffer_size=1,
    #     breakpoint_threshold_type="percentile",
    #     breakpoint_threshold_amount=95,
    #     sentence_split_regex=CHINESE_SENTENCE_SPLIT_REGEX,
    # ).split_documents(sections)
    # assert chunks
    # for chunk in chunks:
    #     print(f"\n语义分块 {chunk.metadata}\n{chunk.page_content}")
