"""Verify the public 27-page review packet and reports. No network or model calls."""
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]


def require(ok, name):
    if not ok:
        raise SystemExit("Mismatch: " + name)


info = json.loads((HERE / "method.json").read_bytes())
packet = bytearray(info["question"].encode("utf-8"))
names = set()
for item in info["files"]:
    path = item["path"]
    require(path not in names, path)
    names.add(path)
    data = (ROOT / path).read_bytes()
    blob = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    require(blob == item["git_blob"], path)
    packet.extend(f"\n\n===== {path} =====\n".encode() + data)
require(len(names) == 12, "number of inputs")
require(sha256(packet).hexdigest() == info["packet_sha256"], "framed attachment")
require(sha256((ROOT / "paper/alphaxiv.pdf").read_bytes()).hexdigest()
        == info["reviewed_pdf_sha256"], "27-page PDF")
for review in info["reviews"]:
    if review.get("report"):
        data = (HERE / review["report"]).read_bytes()
        require(sha256(data).hexdigest() == review["report_sha256"], review["report"])
        print("Verified", review["report"])
print("Verified the 12 inputs, common question, text packet and reviewed PDF.")
