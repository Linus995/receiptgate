"""CLI: receiptgate verify|init|ledger|mcp."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import (
    TEMPLATES,
    append_ledger,
    load_contract,
    render_markdown,
    verify_contract,
    verify_ledger,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="receiptgate",
        description="Fail-closed proof-of-completion gate for AI agents. "
                    "The agent's claim is not evidence; the receipt is.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_verify = sub.add_parser("verify", help="Verify a task contract")
    p_verify.add_argument("contract", help="Contract JSON file")
    p_verify.add_argument("--cwd", default=".", help="Working directory for checks")
    p_verify.add_argument("--ledger", help="Append receipt to this JSONL ledger")
    p_verify.add_argument("--out", help="Write Markdown receipt to this path")
    p_verify.add_argument("--json", action="store_true", help="Print JSON receipt")

    p_init = sub.add_parser("init", help="Write a starter contract")
    p_init.add_argument("--template", choices=sorted(TEMPLATES), default="coding")
    p_init.add_argument("--out", default="receiptgate.contract.json")

    p_ledger = sub.add_parser("ledger", help="Verify a receipt ledger chain")
    p_ledger.add_argument("ledger")

    sub.add_parser("mcp", help="Run as an MCP stdio server")

    args = parser.parse_args(argv)

    if args.command == "init":
        Path(args.out).write_text(
            json.dumps(TEMPLATES[args.template], indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
        print(f"Wrote {args.template} contract to {args.out}")
        return 0

    if args.command == "ledger":
        result = verify_ledger(args.ledger)
        print(json.dumps(result, indent=2))
        return 0 if result["passed"] else 1

    if args.command == "mcp":
        from .mcp_server import serve
        return serve()

    contract = load_contract(args.contract)
    receipt = verify_contract(contract, cwd=args.cwd)
    if args.ledger:
        receipt = append_ledger(receipt, args.ledger)
    if args.json:
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
    else:
        report = render_markdown(receipt)
        if args.out:
            Path(args.out).write_text(report, encoding="utf-8")
            print(f"Receipt written to {args.out}")
        else:
            print(report)
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
