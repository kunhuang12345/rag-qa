from langchain.messages import SystemMessage
from langchain_core.messages import HumanMessage
from langchain_experimental.text_splitter import SemanticChunker
from langchain_text_splitters import ExperimentalMarkdownSyntaxTextSplitter
from markitdown import MarkItDown
from rag_qa.infra.model_clients import embeddings, markdown_restore_model, ingest_ocr_model
from rag_qa.prompts import MARKDOWN_RESTORE_PROMPT
from tokenizers import Tokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter


FILE_PATH = "C:\\Users\\Administrator\\Desktop\\langchain\\rag-qa\\开发文档\\01-需求文档.md"  # 填写本地文件路径
CHINESE_SENTENCE_SPLIT_REGEX = r"\r?\n(?:[ \t]*\r?\n)+|\r?\n|(?<=[。！？；])"
ENGLISH_SENTENCE_SPLIT_REGEX = r"\r?\n(?:[ \t]*\r?\n)+|\r?\n|(?<=[.?!])[ \t]+"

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



def test_pdf_ingest():
    parser = MarkItDown(
        enable_plugins=True,
        llm_client=ingest_ocr_model.root_client,
        llm_model=ingest_ocr_model.model_name,
    )
    raw = parser.convert_local(path=FILE_PATH).markdown
    print(f"\n原始 Markdown\n{raw}")

    instruction = SystemMessage(content=MARKDOWN_RESTORE_PROMPT)

    restored_parts = [] 
    print(f"\n整理后的 Markdown:\n")

    for part in splitter.split_text(raw):
        chunks = markdown_restore_model.stream(
            input=[
                instruction,
                HumanMessage(content=part),
            ]
        )
        for chunk in chunks:
            print(chunk.text, end="", flush=True)
            restored_parts.append(chunk.text)
    restored = "".join(restored_parts)

    sections = ExperimentalMarkdownSyntaxTextSplitter(strip_headers=True).split_text(text=restored)
    print(sections)
    assert sections, (
        f"Markdown 分段为空，原始字符数={len(raw)}，整理后字符数={len(restored)}，"
        f"开头={restored[:120]!r}，结尾={restored[-120:]!r}"
    )
    chunks = SemanticChunker(
        embeddings=embeddings,
        buffer_size=1,
        breakpoint_threshold_type="percentile",
        breakpoint_threshold_amount=95,
        sentence_split_regex=CHINESE_SENTENCE_SPLIT_REGEX,
    ).split_documents(sections)
    assert chunks
    for chunk in chunks:
        print(f"\n语义分块 {chunk.metadata}\n{chunk.page_content}")
