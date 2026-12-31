"""Verify the third review against its pinned inputs. No network calls.

From the repository root run python3 -B paper/reviews/round3/verify_packet.py.
By default prefer the archived inputs where present. If paper or code has moved on, pass
--source-root pointing to a separate checkout of the recorded public revision.
The review files and method record always come from this script's directory.
"""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def require(actual, expected, name):
    if actual != expected:
        raise SystemExit(f"Mismatch for {name}. Check the review date and --source-root.")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--source-root", type=Path)
    explicit = args.parse_args().source_root

    def source(name):
        archived = HERE / "reviewed" / name
        if explicit is None and archived.is_file():
            return archived
        return (explicit or ROOT) / name

    info = json.loads((HERE / "method.json").read_text(encoding="utf-8"))
    packet = bytearray(info["question"].encode("utf-8"))
    names = set()
    for item in info["files"]:
        name = item["path"]
        if name in names:
            raise SystemExit(f"Duplicate input {name}")
        names.add(name)
        body = source(name).read_bytes()
        blob = sha1(f"blob {len(body)}\0".encode() + body).hexdigest()
        require(blob, item["git_blob"], name)
        packet.extend(f"\n\n===== {name} =====\n".encode("utf-8"))
        packet.extend(body)
    require(len(names), 15, "input count")
    require(sha256(packet).hexdigest(), info["carbon"]["request_sha256"], "review text")
    require(sha256(source("paper/alphaxiv.pdf").read_bytes()).hexdigest(),
            info["pdf_sha256"], "PDF")
    for key in ("astra", "carbon"):
        entry = info[key]
        require(sha256((HERE / entry["report"]).read_bytes()).hexdigest(),
                entry["report_sha256"], entry["report"])
    print("Verified 15 review inputs, Carbon request text, edition PDF and both reports.")


if __name__ == "__main__":
    main()
