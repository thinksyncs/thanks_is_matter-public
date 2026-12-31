import sys
import time
import types
from pathlib import Path

# Every case starts from the original courtesy source.
CASES = [
    ("literal_ack", [
        ('if mode == "literal" or ',
         'if (mode == "literal" and not _ACK.fullmatch(text)) or '),
        ('if mode == "ack" and complete:',
         'if mode in ("ack", "literal") and complete:'),
    ], None),
    ("ack_in_model", [
        ('            reply = d.local_reply\n',
         '            reply = d.local_reply\n'
         '            self.model += (("user", text), ("assistant", reply))\n'),
    ], "commit"),
    ("model_on_error", [
        ('            reply = self.backend(request)\n',
         '            self.model = request\n'
         '            reply = self.backend(request)\n'),
    ], "rollback"),
    ("drop_local_original", [
        ('        self.display.extend((("user", text), ("assistant", reply)))\n',
         '        if d.prompt is not None:\n'
         '            self.display.append(("user", text))\n'
         '        self.display.append(("assistant", reply))\n'),
    ], "commit"),
]

def load(name, source):
    module = types.ModuleType(name)
    module.__file__ = str(Path.cwd() / (name + ".py"))
    sys.modules[name] = module
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module

def witness(name, c):
    if name == "literal_ack":
        d = c.project("Thank you.", mode="literal", complete=True)
        assert d.prompt is None and d.local_reply
        return
    calls = []
    def backend(request):
        calls.append(request)
        if name == "model_on_error":
            raise TimeoutError("injected")
        return "OK"
    chat = c.Chat(backend)
    if name == "model_on_error":
        try:
            chat.send("Please return A.", mode="task")
        except TimeoutError:
            pass
        else:
            raise AssertionError("exception missing")
        assert calls == [(("user", "Return A."),)]
        assert chat.model == (("user", "Return A."),) and chat.display == []
    else:
        reply = chat.send("Thanks!", mode="ack", complete=True)
        assert calls == [] and reply
        pair = (("user", "Thanks!"), ("assistant", reply))
        if name == "ack_in_model":
            assert chat.model == pair and chat.display == list(pair)
        else:
            assert chat.model == () and chat.display == [pair[1]]

def main(original, audit_source):
    saved = {name: sys.modules.get(name) for name in ("courtesy", "audit")}
    try:
        load("courtesy", original)
        a = load("audit", audit_source)
        start = time.perf_counter()
        a.main()
        print(f"baseline PASS {time.perf_counter() - start:.6f}s")
        for name, edits, expected in CASES:
            source = original
            for old, new in edits:
                assert source.count(old) == 1, (name, old)
                source = source.replace(old, new, 1)
            c = load("courtesy", source)
            a = load("audit", audit_source)
            witness(name, c)
            start = time.perf_counter()
            try:
                a.main()
            except AssertionError as error:
                if expected is None:
                    assert error.args[0]["marked"] == {"correct": 56, "dropped": 8}
                    reason = "marked: correct=56, dropped=8"
                else:
                    assert error.args == (expected,), error.args
                    reason = expected
                print(f"{name} DETECTED {reason} {time.perf_counter() - start:.6f}s")
            else:
                raise AssertionError(name + ": audit missed fault")
    finally:
        for name, module in saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(*(here.joinpath(name).read_text(encoding="utf-8")
           for name in ("courtesy.py", "audit.py")))
