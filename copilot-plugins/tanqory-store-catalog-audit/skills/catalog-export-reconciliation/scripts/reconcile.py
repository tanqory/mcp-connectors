#!/usr/bin/env python3
"""Compare two normalized catalog and inventory CSVs without network access."""

import argparse
from collections import defaultdict
from urllib.parse import quote
import csv
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


KEY_FIELDS = ("sku", "location")
VALUE_FIELDS = ("product_handle", "variant_id", "price", "currency", "available")
FIELDS = KEY_FIELDS + VALUE_FIELDS


def load_snapshot(path):
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames is None or len(reader.fieldnames) != len(
            set(reader.fieldnames)
        ):
            raise ValueError(f"{path}: missing or duplicate column headers")
        missing = set(FIELDS) - set(reader.fieldnames)
        if missing:
            raise ValueError(f"{path}: missing columns {', '.join(sorted(missing))}")
        for row in reader:
            where = f"{path}:{reader.line_num}"
            if None in row or any(row[field] is None for field in FIELDS):
                raise ValueError(f"{where}: column count does not match header")
            for field in FIELDS:
                if not row[field] or row[field] != row[field].strip():
                    raise ValueError(f"{where}: {field} is empty or has edge whitespace")
            key = tuple(row[field] for field in KEY_FIELDS)
            if key in records:
                raise ValueError(f"{where}: duplicate SKU/location {key!r}")
            try:
                if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", row["price"]):
                    raise InvalidOperation
                price = Decimal(row["price"])
            except InvalidOperation:
                raise ValueError(f"{where}: invalid decimal price") from None
            if not price.is_finite() or price < 0:
                raise ValueError(f"{where}: price must be finite and nonnegative")
            if not re.fullmatch(r"[A-Z]{3}", row["currency"]):
                raise ValueError(f"{where}: currency must be a three-letter uppercase code")
            if not re.fullmatch(r"-?[0-9]+", row["available"]):
                raise ValueError(f"{where}: available must be an integer")
            records[key] = {
                "product_handle": row["product_handle"],
                "variant_id": row["variant_id"],
                "price": price,
                "currency": row["currency"],
                "available": int(row["available"]),
            }
    if not records:
        raise ValueError("Catalog contains no data rows")
    return records


def key_record(key):
    return dict(zip(KEY_FIELDS, key))


def json_value(value):
    return str(value) if isinstance(value, Decimal) else value


def product_routes(records):
    routes = defaultdict(set)
    handles = {}
    for (sku, _location), row in records.items():
        handle = row["product_handle"]
        if handle in {".", ".."} or "/" in handle or chr(92) in handle:
            raise ValueError("A handle must be one path segment")
        if handles.setdefault(sku, handle) != handle:
            raise ValueError("One SKU maps to multiple handles within a snapshot")
        routes["/products/" + quote(handle, safe="")].add(sku)
    return routes


def lineage(before, after):
    """Classify product splits and merges independently of warehouse changes."""
    left, right = product_routes(before), product_routes(after)
    by_sku = {sku: path for path, group in right.items() for sku in group}
    paths = {old: sorted({by_sku[s] for s in skus if s in by_sku}) for old, skus in left.items()}
    reverse = defaultdict(set)
    for old, targets in paths.items():
        for target in targets:
            reverse[target].add(old)
    changes = []
    for old, targets in sorted(paths.items()):
        missing = left[old] - by_sku.keys()
        codes = []
        if missing:
            codes.append("retired_skus")
        if len(targets) > 1:
            codes.append("split")
        if any(len(reverse[path]) > 1 for path in targets):
            codes.append("merge")
        if old in right and left[old].isdisjoint(right[old]):
            codes.append("reused_path")
        if targets and old not in targets:
            codes.append("moved")
        if codes:
            changes.append(dict(source=old, targets=targets, retired=len(missing), flags=codes))
    return changes


def compare(expected, observed):
    missing = [key_record(key) for key in sorted(expected.keys() - observed.keys())]
    unexpected = [key_record(key) for key in sorted(observed.keys() - expected.keys())]
    changes = []
    for key in sorted(expected.keys() & observed.keys()):
        fields = {}
        for field in VALUE_FIELDS:
            left = expected[key][field]
            right = observed[key][field]
            if left != right:
                fields[field] = {
                    "expected": json_value(left),
                    "observed": json_value(right),
                }
        if fields:
            changes.append({**key_record(key), "fields": fields})
    return {
        "summary": {
            "expected_rows": len(expected),
            "observed_rows": len(observed),
            "missing": len(missing),
            "unexpected": len(unexpected),
            "changed": len(changes),
        },
        "product_lineage": lineage(expected, observed),
        "missing": missing,
        "unexpected": unexpected,
        "changed": changes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    try:
        report = compare(load_snapshot(args.expected), load_snapshot(args.observed))
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if any(report[name] for name in ("missing", "unexpected", "changed")) else 0


if __name__ == "__main__":
    sys.exit(main())
