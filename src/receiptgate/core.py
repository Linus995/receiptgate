"""ReceiptGate core: verify agent task contracts against observable evidence.

An agent saying "done" is a claim, not evidence. A *contract* (owned by the
human or CI, not by the agent) declares what must be true when the task is
done. ReceiptGate re-checks every clause itself and issues a hash-chained
receipt. If any clause fails, the gate fails closed.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class CheckResult:
    name: str
    type: str
    passed: bool
    detail: str
    evidence: dict = field(default_factory=dict)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --- Individual checks ------------------------------------------------------

def check_command(spec: dict, cwd: Path) -> CheckResult:
    name = spec.get("name", spec.get("run", "command"))
    timeout = int(spec.get("timeout", 120))
    try:
        proc = subprocess.run(
            spec["run"], shell=True, cwd=cwd, timeout=timeout,
            capture_output=True, text=True,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        expect_exit = int(spec.get("expect_exit", 0))
        ok = proc.returncode == expect_exit
        detail = f"exit {proc.returncode} (expected {expect_exit})"
        needle = spec.get("stdout_contains")
        if needle:
            found = needle in out
            ok = ok and found
            detail += f"; stdout {'contains' if found else 'missing'} {needle!r}"
        return CheckResult(name, "command", ok, detail, {
            "exit_code": proc.returncode,
            "output_sha256": _sha256_bytes(out.encode()),
            "output_tail": out[-500:],
        })
    except subprocess.TimeoutExpired:
        return CheckResult(name, "command", False, f"timed out after {timeout}s")
    except Exception as exc:  # noqa: BLE001 - report, never crash the gate
        return CheckResult(name, "command", False, f"error: {exc}")


def check_file(spec: dict, cwd: Path) -> CheckResult:
    path = cwd / spec["path"]
    name = spec.get("name", f"file {spec['path']}")
    if not path.is_file():
        return CheckResult(name, "file", False, f"missing: {spec['path']}")
    data = path.read_bytes()
    digest = _sha256_bytes(data)
    ok, notes = True, [f"{len(data)} bytes", f"sha256 {digest[:12]}…"]
    min_bytes = spec.get("min_bytes")
    if min_bytes is not None and len(data) < int(min_bytes):
        ok = False
        notes.append(f"below min_bytes {min_bytes}")
    if spec.get("sha256") and spec["sha256"] != digest:
        ok = False
        notes.append("sha256 mismatch")
    needle = spec.get("contains")
    if needle:
        found = needle.encode() in data
        ok = ok and found
        notes.append(f"{'contains' if found else 'missing'} {needle!r}")
    fresh = spec.get("fresh_within_seconds")
    if fresh is not None:
        age = time.time() - path.stat().st_mtime
        if age > int(fresh):
            ok = False
            notes.append(f"stale: modified {int(age)}s ago (limit {fresh}s)")
    return CheckResult(name, "file", ok, "; ".join(notes),
                       {"sha256": digest, "bytes": len(data)})


def check_http(spec: dict, cwd: Path) -> CheckResult:
    url = spec["url"]
    name = spec.get("name", f"http {url}")
    timeout = int(spec.get("timeout", 30))
    expect_status = int(spec.get("expect_status", 200))
    req = urllib.request.Request(url, headers={"User-Agent": "receiptgate/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, body = resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        status, body = exc.code, exc.read() if hasattr(exc, "read") else b""
    except Exception as exc:  # noqa: BLE001
        return CheckResult(name, "http", False, f"error: {exc}")
    ok = status == expect_status
    notes = [f"status {status} (expected {expect_status})", f"{len(body)} bytes"]
    needle = spec.get("body_contains")
    if needle:
        found = needle.encode() in body
        ok = ok and found
        notes.append(f"{'contains' if found else 'missing'} {needle!r}")
    return CheckResult(name, "http", ok, "; ".join(notes),
                       {"status": status, "body_sha256": _sha256_bytes(body)})


def check_git_scope(spec: dict, cwd: Path) -> CheckResult:
    name = spec.get("name", "git scope")
    allowed = spec.get("allowed_paths", [])
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain"], cwd=cwd,
            capture_output=True, text=True, timeout=30,
        )
    except Exception as exc:  # noqa: BLE001
        return CheckResult(name, "git_scope", False, f"error: {exc}")
    if proc.returncode != 0:
        return CheckResult(name, "git_scope", False,
                           f"git status failed: {proc.stderr.strip()[:200]}")
    changed = []
    for line in proc.stdout.splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ")[-1]
        changed.append(path)
    outside = [p for p in changed
               if not any(p == a or p.startswith(a.rstrip("/") + "/")
                          for a in allowed)]
    ok = not outside
    detail = (f"{len(changed)} changed path(s), all in scope" if ok
              else f"out-of-scope changes: {', '.join(outside[:10])}")
    return CheckResult(name, "git_scope", ok, detail, {"changed": changed})


def check_json_field(spec: dict, cwd: Path) -> CheckResult:
    path = cwd / spec["path"]
    name = spec.get("name", f"json {spec['path']}:{spec.get('field')}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return CheckResult(name, "json_field", False, f"cannot read JSON: {exc}")
    value = data
    for part in str(spec["field"]).split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            return CheckResult(name, "json_field", False,
                               f"field {spec['field']!r} not found")
    if "equals" in spec:
        ok = value == spec["equals"]
        return CheckResult(name, "json_field", ok,
                           f"{spec['field']} = {value!r} (expected {spec['equals']!r})",
                           {"value": value})
    if "min" in spec:
        ok = isinstance(value, (int, float)) and value >= spec["min"]
        return CheckResult(name, "json_field", ok,
                           f"{spec['field']} = {value!r} (min {spec['min']})",
                           {"value": value})
    return CheckResult(name, "json_field", True,
                       f"{spec['field']} = {value!r}", {"value": value})


CHECKERS = {
    "command": check_command,
    "file": check_file,
    "http": check_http,
    "git_scope": check_git_scope,
    "json_field": check_json_field,
}


# --- Contract verification + receipts --------------------------------------

def load_contract(path: str) -> dict:
    contract = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(contract, dict) or not contract.get("checks"):
        raise ValueError("Contract must be a JSON object with a non-empty 'checks' list")
    for check in contract["checks"]:
        if check.get("type") not in CHECKERS:
            raise ValueError(f"Unknown check type: {check.get('type')!r} "
                             f"(supported: {sorted(CHECKERS)})")
    return contract


def verify_contract(contract: dict, cwd: str = ".") -> dict:
    base = Path(cwd).resolve()
    results = [CHECKERS[c["type"]](c, base) for c in contract["checks"]]
    receipt = {
        "task": contract.get("task", "(unnamed task)"),
        "verified_at": _now_iso(),
        "cwd": str(base),
        "passed": all(r.passed for r in results),
        "checks": [
            {"name": r.name, "type": r.type, "passed": r.passed,
             "detail": r.detail, "evidence": r.evidence}
            for r in results
        ],
    }
    receipt["receipt_hash"] = _receipt_hash(receipt, prev_hash="")
    return receipt


def _receipt_hash(receipt: dict, prev_hash: str) -> str:
    payload = {k: v for k, v in receipt.items() if k != "receipt_hash"}
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return _sha256_bytes((prev_hash + canonical).encode())


def append_ledger(receipt: dict, ledger_path: str) -> dict:
    """Append receipt to a hash-chained JSONL ledger (tamper-evident)."""
    path = Path(ledger_path)
    prev_hash = ""
    if path.is_file() and path.stat().st_size:
        last = path.read_text(encoding="utf-8").strip().splitlines()[-1]
        prev_hash = json.loads(last).get("receipt_hash", "")
    entry = dict(receipt)
    entry["prev_hash"] = prev_hash
    entry["receipt_hash"] = _receipt_hash(entry, prev_hash)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def verify_ledger(ledger_path: str) -> dict:
    path = Path(ledger_path)
    if not path.is_file():
        return {"entries": 0, "passed": False, "detail": "ledger not found"}
    prev_hash, count = "", 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        count += 1
        if entry.get("prev_hash") != prev_hash:
            return {"entries": count, "passed": False,
                    "detail": f"chain break at entry {count}: prev_hash mismatch"}
        if entry.get("receipt_hash") != _receipt_hash(entry, prev_hash):
            return {"entries": count, "passed": False,
                    "detail": f"entry {count} was modified after issuance"}
        prev_hash = entry["receipt_hash"]
    return {"entries": count, "passed": count > 0,
            "detail": f"{count} receipt(s), chain intact"}


def render_markdown(receipt: dict) -> str:
    lines = [
        f"# ReceiptGate: {'✅ PASS' if receipt['passed'] else '❌ FAIL'}",
        "",
        f"- Task: {receipt['task']}",
        f"- Verified at: {receipt['verified_at']}",
        f"- Receipt hash: `{receipt['receipt_hash'][:16]}…`",
        "",
        "| Check | Type | Result | Detail |",
        "|---|---|---|---|",
    ]
    for c in receipt["checks"]:
        detail = c["detail"].replace("|", "\\|")
        lines.append(f"| {c['name']} | {c['type']} | "
                     f"{'✅' if c['passed'] else '❌'} | {detail} |")
    lines += ["", "> The agent's claim is not evidence. "
                  "Every row above was re-checked by ReceiptGate itself."]
    return "\n".join(lines) + "\n"


TEMPLATES = {
    "coding": {
        "task": "Implement the feature and prove it",
        "checks": [
            {"type": "command", "name": "tests pass",
             "run": "python -m pytest -q", "expect_exit": 0},
            {"type": "git_scope", "name": "only expected paths changed",
             "allowed_paths": ["src/", "tests/"]},
        ],
    },
    "publishing": {
        "task": "Publish the artifact and prove it is live",
        "checks": [
            {"type": "file", "name": "artifact exists and is fresh",
             "path": "dist/output.mp4", "min_bytes": 100000,
             "fresh_within_seconds": 86400},
            {"type": "http", "name": "published page is live",
             "url": "https://example.com/post/123", "expect_status": 200,
             "body_contains": "expected title"},
        ],
    },
    "data": {
        "task": "Produce the dataset and prove its shape",
        "checks": [
            {"type": "file", "name": "dataset written",
             "path": "data/result.json", "min_bytes": 2},
            {"type": "json_field", "name": "row count meets target",
             "path": "data/result.json", "field": "count", "min": 100},
        ],
    },
}
