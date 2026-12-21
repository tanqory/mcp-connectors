#!/usr/bin/env python3
"""Build deterministic file-level inventories of theme directories or ZIPs."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath


def validate_path(name):
    path = PurePosixPath(name)
    if (
        not name
        or "\\" in name
        or name.startswith("/")
        or re.match(r"^[A-Za-z]:", name)
        or any(part in ("", ".", "..") for part in name.split("/"))
        or path.is_absolute()
    ):
        raise ValueError(f"unsafe artifact path: {name!r}")


def file_digest(stream):
    digest = hashlib.sha256()
    size = 0
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
        size += len(chunk)
    return {"sha256": digest.hexdigest(), "bytes": size}


def register_path(name, names):
    validate_path(name)
    folded = name.casefold()
    previous = names.get(folded)
    if previous is not None:
        raise ValueError(f"duplicate or case-colliding paths: {previous!r}, {name!r}")
    names[folded] = name


def raise_walk_error(error):
    raise error


def scan_directory(root):
    records, names = {}, {}
    for location, folders, filenames in os.walk(
        root, followlinks=False, onerror=raise_walk_error
    ):
        directory = Path(location)
        for filename in folders + filenames:
            path = directory / filename
            if path.is_symlink():
                raise ValueError(f"symbolic link in artifact: {path.relative_to(root)}")
            name = path.relative_to(root).as_posix()
            register_path(name, names)
            if path.is_dir():
                continue
            if not path.is_file():
                raise ValueError(f"unsupported file type: {name}")
            with path.open("rb") as source:
                records[name] = file_digest(source)
    return records


def scan_zip(path):
    records, names = {}, {}
    with zipfile.ZipFile(path) as archive:
        for member in archive.infolist():
            name = member.filename
            if member.is_dir():
                name = name.rstrip("/")
            register_path(name, names)
            mode = member.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError(f"symbolic link in ZIP: {name}")
            if member.is_dir():
                continue
            file_type = stat.S_IFMT(mode)
            if file_type not in (0, stat.S_IFREG):
                raise ValueError(f"unsupported ZIP entry type: {name}")
            with archive.open(member) as source:
                records[name] = file_digest(source)
    # ZIPs need not include explicit parent directories. Reject paths where a
    # file stands in for a directory, or parents collide only by case.
    parents = {}
    for name in records:
        for parent in PurePosixPath(name).parents:
            if parent == PurePosixPath("."):
                continue
            parent_name = parent.as_posix()
            folded = parent_name.casefold()
            collision = names.get(folded)
            if collision and (collision != parent_name or collision in records):
                raise ValueError(f"file or directory collision: {parent_name!r}")
            previous = parents.setdefault(folded, parent_name)
            if previous != parent_name:
                raise ValueError(f"case-colliding directories: {previous!r}, {parent_name!r}")
    return records


def inventory(path):
    if path.is_symlink():
        raise ValueError(f"symbolic link artifact: {path}")
    if path.is_dir():
        return scan_directory(path)
    if path.is_file():
        return scan_zip(path)
    raise ValueError(f"artifact must be a directory or ZIP: {path}")


def fingerprint(records):
    encoded = json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compare(baseline, candidate):
    added = [
        {"path": name, **candidate[name]}
        for name in sorted(candidate.keys() - baseline.keys())
    ]
    removed = [
        {"path": name, **baseline[name]}
        for name in sorted(baseline.keys() - candidate.keys())
    ]
    changed = [
        {"path": name, "baseline": baseline[name], "candidate": candidate[name]}
        for name in sorted(baseline.keys() & candidate.keys())
        if baseline[name] != candidate[name]
    ]
    return {
        "baseline_fingerprint": fingerprint(baseline),
        "candidate_fingerprint": fingerprint(candidate),
        "baseline_files": len(baseline),
        "candidate_files": len(candidate),
        "added": added,
        "removed": removed,
        "changed": changed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        report = compare(inventory(args.baseline), inventory(args.candidate))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if any(report[name] for name in ("added", "removed", "changed")) else 0


if __name__ == "__main__":
    sys.exit(main())
