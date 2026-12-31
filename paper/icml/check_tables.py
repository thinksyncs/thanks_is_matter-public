"""Compare the ICML paper's numerical rows with the archived, per-item records.

Usage: python3 -B paper/icml/check_tables.py
Also run the repository's check_natural_results.py for routing and ID checks.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
sys.path.insert(0, str(HERE.parents[1]))
from expressions import cases, score

SOURCE = (HERE / "paper.tex").read_text(encoding="utf-8")


def table(name):
    body = SOURCE.split("\\label{tab:" + name + "}", 1)[1].split("\\midrule", 1)[1]
    body = body.split("\\bottomrule", 1)[0].replace("\\midrule", "")
    return [[cell.strip() for cell in line.split("&")]
            for line in body.split("\\\\") if "&" in line]


def compare(name, expected):
    actual = table(name)
    if actual != expected:
        raise ValueError(f"{name}: {actual!r} != {expected!r}")
    print(name, len(actual), "verified rows")


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def totals(items, arm):
    calls = [item["arms"][arm] for item in items]
    return (sum(len(a["prompt_ids"]) for a in calls),
            sum(len(a["new_ids"]) for a in calls),
            sum(a["answer"] == r["target"] for a, r in zip(calls, items)))


def inputs(label, split, items):
    plain, full, single = (totals(items, arm)[0] for arm in ("plain", "full", "single"))
    delta = single - plain
    return [label, split, str(plain), str(full), str(single), f"$+{delta}$" if delta else "0"]


def main():
    summary, detail = [], []
    for name, model, short in (("natural_qwen.json", "Qwen2.5-0.5B", "0.5B"),
                               ("natural_qwen3.json", "Qwen3-4B", "4B")):
        records = read(name)["records"]
        for group in ("supported", "uncovered"):
            items = [r for r in records if r["group"] == group]
            label = group.capitalize()
            summary.append(inputs(short if group == "supported" else "", label, items))
            cells = ["/".join(map(str, totals(items, arm)))
                     for arm in ("plain", "full", "single")]
            same = sum(all(r["arms"]["single"][k] == r["arms"]["plain"][k]
                           for k in ("prompt_ids", "new_ids")) for r in items)
            detail.append([model if group == "supported" else "", label, *cells,
                           f"{same}/{len(items)}"])
        summary.append(inputs("", "All", records))

    compare("inputs", summary)
    compare("qwen", detail)
    hosted = [read("hosted_six.json"), read("hosted_twelve.json")]
    hosted_rows = []
    for key, surface in (("chatgpt", "ChatGPT web"), ("vertex", "Gemini 3.5 Flash")):
        correct = []
        for arm in "ABCR":
            hits = 0
            for bigger, batch in enumerate(hosted):
                obs = batch[key]["observations"][arm]
                answer = "\n".join(obs["nonempty_lines"]) if key == "chatgpt" else obs["answer"]
                hits += sum(score(cases(bool(bigger)), answer))
            correct.append(str(hits))
        hosted_rows.append([surface, "Correct of 18", *correct])
    for label, key in (("Input", "prompt"), ("Answer", "candidates"),
                       ("Reasoning", "thoughts"), ("Total", "total")):
        totals_by_arm = [sum(batch["vertex"]["observations"][arm]["usage"][key + "TokenCount"]
                             for batch in hosted) for arm in "ABCR"]
        hosted_rows.append(["", label + " tokens", *[f"{v:,}" for v in totals_by_arm]])
    compare("hosted", hosted_rows)

    audit = read("history_audit.json")["indexed"]
    controls = (("declared", "Honor choices"), ("cycle", "Cycle choices"),
                ("reuse_display", "Reuse display"), ("no_call", "Skip all calls"),
                ("stale", "Reuse first reply"))
    compare("controls", [[label] + [str(audit[key][field])
                                    for field in ("display", "requests", "history")]
                         for key, label in controls])

    report = read("delivery_audit.json")
    fields = ("failed_anchors", "failed_display_links", "failed_backend_links", "incorrect_paths")
    names = (("none", "Honor the declaration"), ("keep_all_local", "Keep every closing local"),
             ("send_all", "Send every closing"), ("hide_local", "Hide local closings"),
             ("after_literal", "Send local after literal"))
    compare("switch", [[label] + [str(report["policies"][key][f]) for f in fields]
                       for key, label in names])


if __name__ == "__main__":
    main()
