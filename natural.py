"""One message per send. No inferred private intent, UI fields or extra model.

This is a task assistant with a fixed delivery convention, not a filter to
install on general-purpose chat. Unsupported text goes to the backend intact.
The raw application input can contain arbitrary data. Keep logs ephemeral.
"""
from dataclasses import dataclass
from pathlib import Path
import json
import re
from typing import Callable

from courtesy import Chat, Decision, History

RULES = json.loads(Path(__file__).with_name("natural_rules.json").read_text(encoding="utf-8"))
PATTERNS = tuple(map(re.compile, RULES["patterns"]))


@dataclass(frozen=True)
class Route:
    kind: str
    body: str | None
    prefix: str = ""
    suffix: str = ""


def route(text: str, completed: bool) -> Route:
    """Exact whole-message recognizer. Ambiguity falls back to literal input."""
    if not isinstance(text, str) or not isinstance(completed, bool):
        raise TypeError("expected text and application completion state")
    if not text.strip():
        raise ValueError("empty message")
    if completed and text in RULES["ack"]:
        return Route("local", None)
    candidates = []
    for left in RULES["prefixes"]:
        if not text.startswith(left):
            continue
        for right in RULES["suffixes"]:
            if not text.endswith(right) or len(left) + len(right) >= len(text):
                continue
            core = text[len(left):len(text)-len(right)]
            if any(pattern.fullmatch(core) for pattern in PATTERNS):
                candidates.append(Route("task", core, left, right))
    return candidates[0] if len(candidates) == 1 else Route("literal", text)


class Assistant:
    """A serial service. A completed call is a finished task in this service.

    A failed attempt keeps the committed histories and clears completion.
    A local acknowledgment leaves the previous completion flag unchanged.
    """
    def __init__(self, backend: Callable[[History], str]):
        self._chat = Chat(backend)
        self._completed = False

    @property
    def transcript(self):
        return self._chat.transcript

    @property
    def model(self):
        return self._chat.model

    @property
    def completed(self):
        return self._completed

    def send(self, text: str) -> str:
        selected = route(text, self._completed)
        if selected.kind == "local":
            reply = "どういたしまして。" if "ありがとう" in text else "You're welcome."
            return self._chat._deliver(Decision(text, None, reply))
        self._completed = False
        if selected.kind == "literal":
            reply = self._chat.send(text)
        else:
            reply = self._chat.send_parts(selected.body, before=selected.prefix,
                                          after=selected.suffix)
        self._completed = True
        return reply
