```python
"""llm_layer: local LLM + regex flagging for interview transcripts (A+ scope)."""

from .schema import TAGS, SYSTEM_PROMPT
from .backend import flag_chunk_llm, MODEL
from .core import (
    chunk_by_turns,
    regex_flags,
    locate_llm_flags,
    merge,
    enforce_consistency,
    build_markup,
    build_json,
)

__all__ = [
    "TAGS", "SYSTEM_PROMPT",
    "flag_chunk_llm", "MODEL",
    "chunk_by_turns", "regex_flags", "locate_llm_flags",
    "merge", "enforce_consistency", "build_markup", "build_json",
]
