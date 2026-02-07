"""Token counting utilities."""
import tiktoken


# Use cl100k_base (GPT-4 tokenizer) as reference
_encoder = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    """Count tokens in text using GPT-4 tokenizer."""
    return len(_encoder.encode(text))


def compare_tokens(slop_source: str, python_source: str) -> dict:
    """Compare token counts between SlopScript and Python."""
    slop_tokens = count_tokens(slop_source)
    python_tokens = count_tokens(python_source)
    savings = python_tokens - slop_tokens
    savings_percent = (savings / python_tokens * 100) if python_tokens > 0 else 0

    return {
        "slop_tokens": slop_tokens,
        "python_tokens": python_tokens,
        "savings": savings,
        "savings_percent": round(savings_percent, 1),
    }
