"""Download immutable audit inputs and verify their original LFS hashes."""

import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = json.loads((ROOT / "ml/configs/sources.json").read_text())


def checked_path(name):
    spec = SOURCES[name]
    path = ROOT / "ml/data/raw" / name / spec["revision"] / spec["file"]
    return path


def verify(path, spec):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != spec["sha256"] or path.stat().st_size != spec["bytes"]:
        raise ValueError(f"Snapshot integrity check failed for {path}")


def fetch(name):
    return fetch_file(SOURCES[name], checked_path(name))


def fetch_file(spec, path):
    if path.exists():
        verify(path, spec)
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{spec['file']}"
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as target:
        temp = Path(target.name)
    try:
        with (
            urllib.request.urlopen(url, timeout=90) as response,
            temp.open("wb") as out,
        ):
            shutil.copyfileobj(response, out)
        verify(temp, spec)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", choices=sorted(SOURCES))
    args = parser.parse_args()
    for name in [args.source] if args.source else SOURCES:
        print(fetch(name).relative_to(ROOT))
