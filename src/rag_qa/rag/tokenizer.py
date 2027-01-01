from functools import cache

from tokenizers import CompiledTokenizer, Tokenizer


@cache
def _load_tokenizer(model: str) -> CompiledTokenizer:
    return Tokenizer.from_pretrained(model).compile()


def count_tokens(text: str, *, model: str) -> int:
    tokenizer = _load_tokenizer(model)
    return len(tokenizer.encode(text, add_special_tokens=False, truncation=None, padding=None))
