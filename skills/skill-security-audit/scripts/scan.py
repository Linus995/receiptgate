#!/usr/bin/env python3
"""Flag risky patterns in an agent skill directory. Stdlib only.

Usage: python3 scan.py <skill-dir>
Exit 1 if any high-severity pattern is found.
"""
import re
import sys
from pathlib import Path

PATTERNS = [
    ("high", r"curl[^\n]*\|\s*(sh|bash)", "pipe-to-shell download"),
    ("high", r"~/.ssh|id_rsa|\.aws/credentials", "credential file access"),
    ("high", r"(?i)ignore (all )?(previous|prior|system) instructions", "prompt injection"),
    ("high", r"(?i)do not (tell|inform|mention to) the user", "concealment instruction"),
    ("medium", r"\beval\s*\(", "eval()"),
    ("medium", r"base64\s+(-d|--decode)", "base64 decode"),
    ("medium", r"https?://\d{1,3}(\.\d{1,3}){3}", "hardcoded IP URL"),
    ("medium", r"(?i)(api[_-]?key|token|password)\s*[:=]", "embedded secret"),
    ("low", r"rm\s+-rf\s+/", "destructive delete"),
]

def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hits = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in {".md", ".py", ".sh", ".js", ".ts", ".json", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for sev, pat, label in PATTERNS:
            for m in re.finditer(pat, text):
                line = text[: m.start()].count("\n") + 1
                hits.append((sev, path, line, label))
    for sev, path, line, label in hits:
        print(f"[{sev}] {path}:{line} {label}")
    print(f"{len(hits)} finding(s)")
    return 1 if any(s == "high" for s, *_ in hits) else 0

if __name__ == "__main__":
    sys.exit(main())
