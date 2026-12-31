"""Separate the speaker's transcript from the task context. No LLM at this layer."""
from dataclasses import dataclass, field
import re
from typing import Callable, Literal

Mode = Literal["task", "suffix", "both", "literal", "ack"]
Message = tuple[str, str]
History = tuple[Message, ...]
Backend = Callable[[History], str]

# Restricted templates. Sentence case is restored only for the listed imperatives.
# Enter task mode only when the outer words are addressed to the assistant.
_PREFIX = re.compile(r"^(?:[Pp]lease |[Tt]hank you\. |[Tt]hanks\. |ありがとう。|ありがとうございます。)")
_SUFFIX = re.compile(r"(?: Thank you[.!]| Thanks[.!]|。お願いします。|。ありがとうございます。)\Z")
_ACK = re.compile(r"(?:[Tt]hanks|[Tt]hank you|ありがとう(?:ございます)?)[!！.。]?")
# A standalone expression requires an explicit acknowledgment role and
# completed work. These are whole messages, never substring substitutions.
_LONG_ACK = frozenset({
    "大変ありがとうございました。とても助かりました。",
    "thank you so mach, i am really appreciated it.",
    "thank you so much, i really appreciate it.",
})
_DEPENDENT = re.compile(r"(?i:yes|no|please|yes, please|no, thanks|ok|sure|do it|go ahead|stop|cancel|はい|いいえ|お願い(?:します)?|結構です|やめて|中止|続けて|それで)[!！.。]?")


@dataclass(frozen=True)
class Decision:
    shown: str
    prompt: str | None
    local_reply: str | None = None


def project(text: str, *, mode: Mode, complete: bool = False) -> Decision:
    """A closed set of decorations. Use literal for ambiguous content."""
    if mode not in ("literal", "ack", "task", "suffix", "both") or not text.strip():
        raise ValueError("expected a nonempty message and a known mode")
    if mode == "literal" or "\n" in text or "\r" in text or "`" in text:
        return Decision(text, text)
    if _ACK.fullmatch(text) or text.casefold() in _LONG_ACK:
        if mode == "ack" and complete:
            return Decision(text, None, "どういたしまして。" if "ありがとう" in text else "You're welcome.")
        return Decision(text, text)
    if mode == "ack":  # mixed or unrecognized: never drop an instruction
        return Decision(text, text)
    # Only process the edge(s) the caller has marked as non-content.
    # "Please copy this exact phrase: Thank you." has just ONE marked edge.
    prefix = _PREFIX.match(text) if mode in ("task", "both") else None
    if mode in ("task", "both") and not prefix:
        return Decision(text, text)
    body = text[prefix.end():] if prefix else text
    # For this small imperative vocabulary the agreed base form is sentence case.
    if prefix and text.startswith(("Please ", "please ")) and re.match(
        r"^(?:calculate|return|extract|choose|sort|give|classify|add|copy|explain) ", body
    ):
        body = body[0].upper() + body[1:]
    # A Japanese request suffix starts with the base sentence's punctuation.
    if mode in ("suffix", "both"):
        match = _SUFFIX.search(body)
        if not match:
            return Decision(text, text)
        body = body[:match.start()] + ("。" if match.group().startswith("。") else "")
    if (not body.strip(" 。.!！") or _DEPENDENT.fullmatch(body) or _ACK.fullmatch(body)
            or body != body.strip()):
        return Decision(text, text)
    return Decision(text, body)


@dataclass
class Chat:
    backend: Backend
    display: list[Message] = field(default_factory=list, init=False)
    model: History = field(default=(), init=False)

    def send(self, text: str, *, mode: Mode = "literal", complete: bool = False) -> str:
        return self._deliver(project(text, mode=mode, complete=complete))

    def send_task(self, body: str, *, opening: Literal["", "please ", "Please "] = "") -> str:
        """The caller separates an authored opening from an exact task body.

        No inference, recasing or stripping occurs here. Use send(text) if the
        boundary is uncertain, including when the word is itself task data.
        """
        if opening not in ("", "please ", "Please ") or not body.strip():
            raise ValueError("expected an optional please opening and a nonempty body")
        return self.send_parts(body, before=opening)

    def send_parts(self, body: str, *, before: str = "", after: str = "") -> str:
        """Send only the task field. The caller explicitly marks local fields.

        Both outer fields are opaque, user-authored text. Show the outgoing
        body before sending. Never infer these boundaries from free text.
        Use send(text) for literal data or when the intended scope is unclear.
        """
        if not all(isinstance(s, str) for s in (before, body, after)):
            raise TypeError("each field must be text")
        if not body.strip():
            raise ValueError("a task body is required")
        return self._deliver(Decision(before + body + after, body))

    def _deliver(self, d: Decision) -> str:
        text = d.shown
        if d.prompt is None:
            assert d.local_reply is not None
            reply = d.local_reply
        else:
            request = self.model + (("user", d.prompt),)
            reply = self.backend(request)
            if not isinstance(reply, str):
                raise TypeError("backend must return text")
            self.model = request + (("assistant", reply),)
        self.display.extend((("user", text), ("assistant", reply)))
        return reply
