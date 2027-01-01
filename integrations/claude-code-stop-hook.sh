#!/usr/bin/env bash
# Claude Code Stop hook: block turn end until the contract passes.
# Wire in .claude/settings.json:
#   "hooks": { "Stop": [{ "hooks": [{ "type": "command",
#     "command": "bash integrations/claude-code-stop-hook.sh" }] }] }
set -u
CONTRACT="${RECEIPTGATE_CONTRACT:-receiptgate.contract.json}"
[ -f "$CONTRACT" ] || exit 0
if receiptgate verify "$CONTRACT" --ledger receipts.jsonl > /tmp/receiptgate-last.txt 2>&1; then
  exit 0
fi
echo "ReceiptGate: task is NOT proven done. Fix the failing clauses:" >&2
cat /tmp/receiptgate-last.txt >&2
exit 2
