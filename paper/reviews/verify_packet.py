"""Check the review packet and the available report offline. Run with Python 3.10+."""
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
    question = info["question"].encode("utf8")
    packet = bytearray(question)
    for entry in info["files"]:
        name = entry["path"]
        raw = (ROOT / name).read_bytes()
        git = sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        require(git == entry["git_blob"], name)
        packet.extend(("\n\n===== " + name + " =====\n").encode("utf8"))
        packet.extend(raw)
    require(sha256(packet).hexdigest() == info["carbon"]["request_sha256"], "packet")
    pdf = (ROOT / "paper" / "alphaxiv.pdf").read_bytes()
    require(sha256(pdf).hexdigest() == info["pdf_sha256"], "PDF")
    for model in ("astra",):
        record = info[model]
        raw = (HERE / record["report"]).read_bytes()
        require(sha256(raw).hexdigest() == record["report_sha256"], model)
    print(f"Verified {len(info['files'])} inputs, review packet, PDF and the available report.")


if __name__ == "__main__":
    verify()
