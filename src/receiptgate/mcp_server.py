"""Minimal MCP stdio server (JSON-RPC 2.0, newline-delimited).

Exposes one tool, `verify_contract`, so MCP-capable agents (Codex, Claude
Code, OpenCode, Cursor, …) can ask ReceiptGate to check a contract — and a
human/CI-owned contract decides what "done" means, not the agent.
"""

from __future__ import annotations

import json
import sys

from .core import verify_contract

TOOLS = [{
    "name": "verify_contract",
    "description": "Verify an agent task contract against observable evidence "
                   "(commands, files, HTTP, git scope, JSON fields). "
                   "Returns a receipt; passed=false means the task is NOT done.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "contract": {"type": "object",
                         "description": "Contract with task + checks list"},
            "cwd": {"type": "string", "default": "."},
        },
        "required": ["contract"],
    },
}]


def handle(request: dict) -> dict | None:
    method = request.get("method", "")
    req_id = request.get("id")
    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "receiptgate", "version": "0.1.0"},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = request.get("params", {})
        if params.get("name") != "verify_contract":
            return {"jsonrpc": "2.0", "id": req_id,
                    "error": {"code": -32602, "message": "unknown tool"}}
        args = params.get("arguments", {})
        receipt = verify_contract(args["contract"], cwd=args.get("cwd", "."))
        result = {
            "content": [{"type": "text",
                         "text": json.dumps(receipt, ensure_ascii=False)}],
            "isError": not receipt["passed"],
        }
    elif method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": f"unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def serve(stdin=None, stdout=None) -> int:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            response = handle(json.loads(line))
        except Exception as exc:  # noqa: BLE001
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": str(exc)}}
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0
