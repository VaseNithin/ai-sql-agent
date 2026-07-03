"""Simple in-memory conversation history.

The last few user requests are passed back into the prompt so
follow-up questions like "now delete that user" have context.
"""

_conversation_memory: list[str] = []

HISTORY_SIZE = 5


def save_memory(user_input: str) -> None:
    _conversation_memory.append(user_input)


def get_memory() -> list[str]:
    """Return the most recent requests (excluding the current one)."""
    return _conversation_memory[-(HISTORY_SIZE + 1):-1]
