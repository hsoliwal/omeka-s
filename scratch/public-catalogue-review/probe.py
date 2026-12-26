#!/usr/bin/env python3
"""Read-only public source review; no PHP, server or network invocation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
LIMIT = 1_000_000
ANCHORS = {
    "application/src/Api/Representation/AbstractResourceEntityRepresentation.php":
        ("title", "displayTitle", "displayDescription", "isPublic"),
    "application/src/Api/Representation/ItemRepresentation.php":
        ("getResourceJsonLdType", "getResourceJsonLd"),
    "application/src/Api/Representation/ValueRepresentation.php": ("value", "isPublic"),
}
REVIEWED = set(ANCHORS) | {"LICENSE", "README.md"}


def read(root, label):
    path = root
    for part in label.split("/"):
        if part in ("", ".", ".."):
            raise ValueError("invalid relative path")
        path = path / part
        if path.is_symlink():
            raise ValueError("linked source path")
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("not a regular file")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("source limit")
    return data


def verify(root):
    pin = json.loads((HERE/"PINS.json").read_text())
    entries = pin["files"]
    if len(entries) != len(REVIEWED) or {r["path"] for r in entries} != REVIEWED:
        raise ValueError("reviewed file set mismatch")
    method_count = 0
    for entry in entries:
        name = entry["path"]
        raw = read(root, name)
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if (blob != entry["git_blob_sha1"]
                or hashlib.sha256(raw).hexdigest() != entry["sha256"]
                or len(raw) != entry["bytes"]):
            raise ValueError("source preimage changed: " + name)
        for method in ANCHORS.get(name, ()):
            pattern = rb"\bpublic\s+function\s+" + method.encode("ascii") + rb"\s*\("
            if not re.search(pattern, raw):
                raise ValueError("reviewed method unavailable: " + method)
            method_count += 1
    return {"base_commit_declared": pin["base_commit"], "verified_files": len(entries),
            "method_anchors": method_count, "source_review": "PASS",
            "runtime_qualified": False, "application_mutation": False,
            "promotion_authority": "NONE"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(verify(args.root.resolve(strict=True)), sort_keys=True))
    except (OSError, ValueError, KeyError) as error:
        p.exit(2, "SOURCE_REVIEW=REFUSED; " + str(error) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
