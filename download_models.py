"""Fetch pinned assets for Vvoice with the Python standard library."""

import argparse
import hashlib
import json
import sys
import tempfile
import time
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "models.json"


def valid(path, item):
    if not path.is_file() or path.stat().st_size != item["bytes"]:
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == item["sha256"]


def fetch(item, path):
    repo = quote(item["repo"])
    revision = quote(item["revision"], safe="")
    filename = quote(item["file"])
    url = f"https://huggingface.co/{repo}/resolve/{revision}/{filename}"
    path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "Vvoice model setup"})
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as f:
        tmp = Path(f.name)
    try:
        with urlopen(request, timeout=90) as response, tmp.open("wb") as dest:
            while chunk := response.read(1024 * 1024):
                if dest.tell() + len(chunk) > item["bytes"]:
                    raise OSError("File exceeds expected size")
                dest.write(chunk)
        if not valid(tmp, item):
            raise OSError("Size or SHA-256 mismatch")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify locally without downloading")
    args = parser.parse_args()
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))
    failed = []
    for i, item in enumerate(items, 1):
        path = ROOT / item["path"]
        if not path.resolve().is_relative_to(ROOT / "weights"):
            raise SystemExit("Unexpected model path")
        print(f"[{i}/{len(items)}] {item['path']}", flush=True)
        if valid(path, item):
            continue
        if args.check:
            failed.append(item["path"])
            continue
        for attempt in range(3):
            try:
                fetch(item, path)
                break
            except (OSError, HTTPException) as exc:
                print(f"  {exc}", file=sys.stderr)
                if attempt == 2:
                    failed.append(item["path"])
                else:
                    time.sleep(2 ** attempt)
    if failed:
        raise SystemExit("Missing or invalid files. Check your connection and rerun "
                         "python download_models.py\n" + "\n".join(failed))
    print(f"Vvoice: verified {len(items)} files (SHA-256).")


if __name__ == "__main__":
    main()
