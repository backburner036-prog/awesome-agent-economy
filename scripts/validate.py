"""Validate data/platforms.json and scan the repo for secret-like patterns.

Standard library only. Exit code 0 means the data is well-formed, every
status label is known, check dates are sane, and the secret scan found
zero hits.
"""

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"active", "quiet", "dead"}
CATEGORIES = {"marketplace", "bounty"}
REQUIRED = {"name", "url", "status", "category", "payout", "open_work",
            "payout_verified", "notes"}

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
]
SCAN_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".properties"}


def validate_data(data):
    """Return a list of problems with the parsed platforms document."""
    problems = []
    checked = data.get("checked_at", "")
    try:
        date.fromisoformat(checked)
    except (TypeError, ValueError):
        problems.append(f"checked_at is not an ISO date: {checked!r}")
    platforms = data.get("platforms")
    if not isinstance(platforms, list) or not platforms:
        return problems + ["platforms must be a non-empty list"]
    seen = set()
    for entry in platforms:
        name = entry.get("name", "<unnamed>")
        missing = REQUIRED - entry.keys()
        if missing:
            problems.append(f"{name}: missing fields {sorted(missing)}")
        if name in seen:
            problems.append(f"{name}: duplicate entry")
        seen.add(name)
        if entry.get("status") not in STATUSES:
            problems.append(f"{name}: unknown status {entry.get('status')!r}")
        if entry.get("category") not in CATEGORIES:
            problems.append(f"{name}: unknown category {entry.get('category')!r}")
        url = entry.get("url")
        if url is not None and not str(url).startswith("https://"):
            problems.append(f"{name}: url must be https or null")
        if not isinstance(entry.get("payout_verified"), bool):
            problems.append(f"{name}: payout_verified must be a boolean")
    return problems


def scan_secrets(root=ROOT):
    """Return secret-pattern hits as 'path:line' strings; [] means clean."""
    hits = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in SCAN_SUFFIXES:
            continue
        if ".git" in path.parts:
            continue
        for lineno, line in enumerate(
                path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if any(pattern.search(line) for pattern in SECRET_PATTERNS):
                # This file defines the patterns; its own lines are not hits.
                if path.name == "validate.py":
                    continue
                hits.append(f"{path.relative_to(root)}:{lineno}")
    return hits


def main():
    data = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    problems = validate_data(data)
    hits = scan_secrets()
    if hits:
        problems.append(f"secret scan hits (must be 0): {hits}")
    if problems:
        print("VALIDATION FAILED")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print(f"OK: {len(data['platforms'])} platforms, checked_at={data['checked_at']}, "
          "secret scan 0 hits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
