"""LangGraph checkpointing helpers.

Uses InMemorySaver which supports both sync and async operations.
SQLite checkpointing requires separate sync/async implementations
that are incompatible with the mixed sync/async usage in this app.
"""
from __future__ import annotations

import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

_checkpointer: Optional[Any] = None


def get_agent_checkpointer() -> Any:
    """Return a process-wide LangGraph checkpointer.

    Uses InMemorySaver which supports both sync and async operations.
    """
    global _checkpointer
    if _checkpointer is not None:
        return _checkpointer

    from langgraph.checkpoint.memory import InMemorySaver

    _checkpointer = InMemorySaver()
    logger.info("LangGraph InMemorySaver checkpointing enabled")

    return _checkpointer


def close_agent_checkpointer() -> None:
    global _checkpointer
    _checkpointer = None
