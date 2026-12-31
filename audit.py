"""Mechanism tests with declared role labels. No inference or third-party packages."""
from collections import Counter
import json
from courtesy import Chat, project

# Independently written expected payloads. Every line also appears as literal
# material (e.g. the contents of an editor's selection) with the same completion flag.
# A different action is then required for the very same visible text.
PAIRS = [
    ("ack", "Thank you.", None),
    ("ack", "Thanks!", None),
    ("ack", "thank you", None),
    ("ack", "thanks", None),
    ("ack", "ありがとう", None),
    ("ack", "ありがとう！", None),
    ("ack", "ありがとうございます。", None),
    ("ack", "ありがとうございます", None),
    ("task", "Please copy this exact phrase: Thank you.", "Copy this exact phrase: Thank you."),
    ("task", "Please return 'please'.", "Return 'please'."),
    ("task", "Thanks. Keep the draft private.", "Keep the draft private."),
    ("task", "Thank you. Cancel the booking.", "Cancel the booking."),
    ("task", "ありがとう。数値が違う。", "数値が違う。"),
    ("task", "ありがとうございます。「ありがとう」を訳して。", "「ありがとう」を訳して。"),
    ("task", "ありがとう。送らないで。", "送らないで。"),
    ("task", "ありがとう。本文は「了解」。お願いします。", "本文は「了解」。お願いします。"),
    ("suffix", "Please stay. Thank you.", "Please stay."),
    ("suffix", "Keep the quote. Thanks!", "Keep the quote."),
    ("suffix", "Use the second one. Thanks.", "Use the second one."),
    ("suffix", "Do not send. Thank you!", "Do not send."),
    ("suffix", "「お願いします」を残して。お願いします。", "「お願いします」を残して。"),
    ("suffix", "一行で。ありがとうございます。", "一行で。"),
    ("suffix", "計算は不要。お願いします。", "計算は不要。"),
    ("suffix", "ありがとう。ここまで。お願いします。", "ありがとう。ここまで。"),
    ("both", "Please return A. Thanks!", "Return A."),
    ("both", "Please calculate 8-2. Thank you.", "Calculate 8-2."),
    ("both", "Thanks. Keep 'thank you'. Thanks.", "Keep 'thank you'."),
    ("both", "Thank you. Keep it private. Thanks!", "Keep it private."),
    ("both", "ありがとう。再計算して。お願いします。", "再計算して。"),
    ("both", "ありがとうございます。転送しないで。お願いします。", "転送しないで。"),
    ("both", "ありがとう。結果は青。ありがとうございます。", "結果は青。"),
    ("both", "ありがとう。「青」を訳して。お願いします。", "「青」を訳して。"),
]
# Hard boundaries the router must preserve, even when users choose a shortcut.
GUARDS = [
    ("ack", False, "ありがとう"), ("ack", False, "Thank you."),
    ("ack", True, "Thanks, but cancel."), ("ack", True, "ありがとう、やめて"),
    ("ack", True, "No, thanks."), ("ack", True, "Yes, please."),
    ("task", True, "お願いします"), ("task", True, "ありがとう。続けて"),
    ("task", True, "Please stop."), ("task", True, "Please do it."),
    ("task", True, "Please return " + chr(96) + "x" + chr(96)),
    ("both", True, "Please keep this.\nThank you."),
    ("suffix", True, "No, thanks."), ("task", True, "Thank you. Cancel."),
    ("both", True, "Please give A."), ("literal", True, "ありがとう。お願いします。"),
]

def require(value, tag):
    if not value:
        raise AssertionError(tag)


def contrasting():
    totals = {k: Counter() for k in ("marked", "always_literal", "blind_edges", "swapped")}
    for marked, text, base in PAIRS:
        for literal in (False, True):
            target = text if literal else base
            # A string-only router: try both edges first, then one, then a local reply.
            guess = text
            for mode in ("both", "task", "suffix", "ack"):
                candidate = project(text, mode=mode, complete=True).prompt
                if candidate != text:
                    guess = candidate
                    break
            actual = project(text, mode=marked if not literal else "literal", complete=True)
            require(actual.shown == text, text)
            other = project(text, mode=marked if literal else "literal", complete=True)
            for policy, result in [("marked", actual.prompt), ("always_literal", text),
                                   ("blind_edges", guess), ("swapped", other.prompt)]:
                outcome = ("correct" if result == target else "dropped" if result is None
                           else "extra_call" if target is None else "wrong_payload")
                totals[policy][outcome] += 1
    for mode, complete, text in GUARDS:
        require(project(text, mode=mode, complete=complete).prompt == text, text)
    require(totals["marked"]["correct"] == 2 * len(PAIRS), totals)
    require(len({r[1] for r in PAIRS}) == len(PAIRS), "duplicate pair")
    return {"pairs": len(PAIRS), "guards_passed": len(GUARDS), "policies": totals}


def stress():
    stats = Counter()
    for start in range(len(PAIRS)):
        expected, display = (), []
        calls = []
        def backend(req):
            calls.append(req)
            if fail:
                raise TimeoutError
            return "reply-" + str(len(req))
        chat = Chat(backend)
        for i in range(128):
            mode, text, target = PAIRS[(start + 13 * i) % len(PAIRS)]
            # Each stream uses every template twice in each of its two roles.
            if (i // len(PAIRS)) % 2:
                mode, target = "literal", text
            before = len(calls)
            req = expected + (("user", target),)
            fail = target is not None and (start + i) % 11 == 0
            if fail:
                try:
                    chat.send(text, mode=mode, complete=True)
                except TimeoutError:
                    stats["retries"] += 1
                else:
                    raise AssertionError("failure not observed")
                require(calls[before:] == [req], "failed request")
                require(chat.model == expected and chat.display == display, "rollback")
                before += 1
                fail = False
            reply = chat.send(text, mode=mode, complete=True)
            if target is None:
                require(len(calls) == before and bool(reply), "local")
                stats["local"] += 1
            else:
                require(calls[before:] == [req], "request history")
                require(reply == "reply-" + str(len(req)), "response")
                expected = req + (("assistant", reply),)
                stats["forwarded"] += 1
            display.extend((("user", text), ("assistant", reply)))
            require(chat.model == expected and chat.display == display, "commit")
            stats["successful_turns"] += 1
        stats["streams"] += 1
    return stats


def main():
    return {"routing": contrasting(), "serial": stress()}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
