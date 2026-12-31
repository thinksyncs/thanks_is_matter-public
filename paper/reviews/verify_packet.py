"""Check both reports, the two question variants and the reviewed files offline."""
from hashlib import sha1, sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition, message):
    if not condition:
        raise SystemExit("Check failed: " + message)


def verify():
    info = json.loads((HERE / "method.json").read_text(encoding="utf8"))
    attachments = bytearray()
    require(len(info["files"]) == 8, "eight input files")
    for entry in info["files"]:
        name = entry["path"]
        # Preserve the original packet header even for the archived TeX.
        if name == "paper/alphaxiv.tex":
            source = HERE / "reviewed/alphaxiv.tex"
        elif name in {"courtesy.py", "check_history.py"}:
            source = HERE / "round2/reviewed" / name
        else:
            source = ROOT / name
        raw = source.read_bytes()
        git = sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        require(git == entry["git_blob"], name)
        attachments.extend(("\n\n===== " + name + " =====\n").encode("utf8"))
        attachments.extend(raw)

    # Astra read the files directly. Only Carbon received concatenated text.
    common = info["question"].encode("utf8")
    extra = info["carbon"]["additional_question"].encode("utf8")
    require(sha256(common + attachments).hexdigest() ==
            info["carbon"]["earlier_request_sha256"], "earlier question and attachments")
    require(sha256(common + b"\n\n" + extra + attachments).hexdigest() ==
            info["carbon"]["request_sha256"], "completed Carbon request")
    pdf = (HERE / "reviewed" / "alphaxiv.pdf").read_bytes()
    require(sha256(pdf).hexdigest() == info["pdf_sha256"], "PDF")
    for model in ("astra", "carbon"):
        record = info[model]
        raw = (HERE / record["report"]).read_bytes()
        require(sha256(raw).hexdigest() == record["report_sha256"], model)
    print("Verified the 8 inputs, both question variants, PDF and both reports.")


if __name__ == "__main__":
    verify()
