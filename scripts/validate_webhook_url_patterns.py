#!/usr/bin/env python3
"""Structural check for conformance/webhook-url-patterns.yaml.

The vectors are executed by the implementations (admin write path and delivery
worker). This check keeps the file well formed: every vector has a unique id, a
string url and pattern, and a boolean match, and both outcomes are represented.
"""
import re
import sys
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parent.parent / "conformance" / "webhook-url-patterns.yaml"
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def check(doc):
    errors = []
    if not isinstance(doc, dict) or type(doc.get("version")) is not int or doc["version"] != 1:
        return ["top level must be a mapping with version: 1"]
    vectors = doc.get("vectors")
    if not isinstance(vectors, list) or not vectors:
        return ["vectors must be a non-empty list"]
    seen = set()
    outcomes = set()
    for index, vector in enumerate(vectors):
        where = f"vectors[{index}]"
        if not isinstance(vector, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        extra = set(vector) - {"id", "url", "pattern", "match"}
        if extra:
            errors.append(f"{where}: unknown keys {sorted(extra)}")
        vid = vector.get("id")
        if not isinstance(vid, str) or not ID.fullmatch(vid):
            errors.append(f"{where}: id must be lowercase kebab-case")
        elif vid in seen:
            errors.append(f"{where}: duplicate id {vid}")
        else:
            seen.add(vid)
        for key in ("url", "pattern"):
            if not isinstance(vector.get(key), str):
                errors.append(f"{where}: {key} must be a string")
        if not isinstance(vector.get("match"), bool):
            errors.append(f"{where}: match must be true or false")
        else:
            outcomes.add(vector["match"])
    if outcomes != {True, False}:
        errors.append("vectors must include both matching and non-matching cases")
    return errors


def main():
    doc = yaml.safe_load(PATH.read_text(encoding="utf-8"))
    errors = check(doc)
    for error in errors:
        print(f"ERROR: {PATH.name}: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"OK: {PATH.name}: {len(doc['vectors'])} vectors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
