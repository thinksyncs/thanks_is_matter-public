"""Check the reviewed source, PDF, prompts and visible reports. Offline only."""
from hashlib import sha1, sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def verify(data, expected, name):
    if sha256(data).hexdigest() != expected:
        raise SystemExit(f"Different SHA-256 for {name}")


def main():
    meta = json.loads((HERE / "method.json").read_text(encoding="utf-8"))
    packet = bytearray(meta["question"].encode())
    for item in meta["files"]:
        name = item["path"]
        archived = HERE / "reviewed" / name
        content = (archived if archived.is_file() else ROOT / name).read_bytes()
        blob = sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
        if blob != item["git_blob"]:
            raise SystemExit(f"Different Git blob for {name}. Use the reviewed revision.")
        packet.extend(f"\n\n===== {name} =====\n".encode())
        packet.extend(content)
    verify(packet, meta["carbon"]["request_sha256"], "Carbon text input")
    verify((HERE / "reviewed/paper/alphaxiv.pdf").read_bytes(), meta["pdf_sha256"], "PDF")
    for name in ("astra", "carbon"):
        report = meta[name]
        verify((HERE / report["report"]).read_bytes(), report["report_sha256"], name)
    print(f"Verified {len(meta['files'])} inputs, the Carbon text packet, PDF and both reports.")


if __name__ == "__main__":
    main()
