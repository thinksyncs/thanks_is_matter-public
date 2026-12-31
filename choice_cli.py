"""Diagnostic terminal demonstration of per-turn delivery choices. No network or model."""
import json

from courtesy import Chat


def quoted(value):
    """Show exact spaces, newlines and message boundaries."""
    return json.dumps(value, ensure_ascii=False)


def run(chat, read=input, write=print):
    """Read one line per field. No request is sent until explicit confirmation."""
    def choose(prompt, choices, default=None):
        while True:
            answer = read(prompt).strip().lower() or default
            if answer in choices:
                return answer
            write("Choose " + ", ".join(choices) + ".")

    def route(default="literal"):
        return choose(f"Closing destination [literal/local, Enter for {default}]> ",
                      ("literal", "local"), default)

    def closing_field(default="literal"):
        text = read("Closing, including any spaces (Enter to omit)> ")
        if not text:
            return "", "literal"
        if choose("Start closing on a new line? [y/N]> ", ("y", "n"), "n") == "y":
            text = "\n" + text
        return text, route(default)

    write("Literal sends the closing. Local keeps it in your transcript only.")
    while True:
        body = read("Task (Enter to exit)> ")
        if not body:
            return
        if not body.strip():
            write("The task must contain text.")
            continue
        closing, destination = closing_field()
        while True:
            plan = chat.preview(body, closing=closing, destination=destination)
            label = plan.destination if plan.closing else "omitted"
            write("Task " + quoted(plan.body))
            write(f"Closing [{label}] " + quoted(plan.closing))
            write("Your words " + quoted(plan.shown))
            write("Current input " + quoted(plan.prompt))
            write("Full request " + quoted(plan.request))
            options = ["send", "task", "closing", "cancel"]
            if closing:
                options.append("route")
            action = choose("Send, edit or cancel [" + "/".join(options) + "]> ", options)
            if action == "cancel":
                chat.cancel(plan)
                write("Cancelled.")
                break
            if action == "task":
                revised = read("New task (Enter to keep)> ")
                if revised.strip():
                    body = revised
            elif action == "closing":
                closing, destination = closing_field(destination)
            elif action == "route":
                destination = route(destination)
            else:
                try:
                    reply = chat.confirm(plan)
                except (TimeoutError, TypeError, ValueError) as exc:
                    # The attempt consumed the plan. Only a new explicit send
                    # after another preview may issue a second request.
                    write(f"Confirmation failed ({type(exc).__name__}). "
                          "No local commit. The backend may have processed the request. "
                          "Review the draft before sending again, or cancel.")
                    continue
                receipt = chat.receipts[-1]
                label = receipt.destination if receipt.closing else "omitted"
                write(f"You [{label}] " + quoted(chat.display[-2][1]))
                write("Reply " + quoted(reply))
                break


if __name__ == "__main__":
    print("Offline demo. Each reply is the turn number.")
    try:
        run(Chat(lambda request: str((len(request) + 1) // 2)))
    except (EOFError, KeyboardInterrupt):
        print()
