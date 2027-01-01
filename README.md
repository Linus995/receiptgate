# ReceiptGate

**Your agent said "done." ReceiptGate checks.**

[中文说明](README.zh-CN.md)

Coding agents claim completion they didn't achieve: tests never ran, the file
was never written, the post never published, the "fix" touched half the repo.
ReceiptGate is a fail-closed proof-of-completion gate. A human- or CI-owned
**contract** declares what must be true when a task is done; ReceiptGate
re-checks every clause itself — commands, files, HTTP endpoints, git scope,
JSON fields — and issues a hash-chained **receipt**. Any clause fails, the
gate fails. The agent's claim is not evidence; the receipt is.

Works with Codex, Claude Code, OpenCode, Cursor, and any MCP-capable agent.
Zero dependencies, Python 3.9+.

## Quick start

```bash
git clone https://github.com/Linus995/receiptgate.git
cd receiptgate && pip install -e .

receiptgate init --template coding        # writes receiptgate.contract.json
receiptgate verify receiptgate.contract.json --ledger receipts.jsonl
echo $?                                    # 0 = proven done, 1 = not done
receiptgate ledger receipts.jsonl          # verify the hash chain
```

A contract:

```json
{
  "task": "Fix the parser bug and prove it",
  "checks": [
    {"type": "command", "name": "tests pass",
     "run": "python -m pytest -q", "expect_exit": 0},
    {"type": "git_scope", "name": "only parser + tests changed",
     "allowed_paths": ["src/parser.py", "tests/test_parser.py"]}
  ]
}
```

Not just code — external side effects are where agents lie most:

```json
{
  "task": "Publish today's post and prove it is live",
  "checks": [
    {"type": "file", "path": "dist/cover.png", "min_bytes": 10000,
     "fresh_within_seconds": 86400},
    {"type": "http", "url": "https://example.com/posts/today",
     "expect_status": 200, "body_contains": "Today's title"}
  ]
}
```

## Check types

| Type | Proves |
|---|---|
| `command` | A command really ran and exited as expected (output hashed) |
| `file` | File exists, size/hash/content match, optionally fresh (not yesterday's artifact) |
| `http` | URL is live with expected status and content |
| `git_scope` | Agent only touched allowed paths |
| `json_field` | Structured output has the required value/count |

## Integrations

- **MCP server**: `receiptgate mcp` — agents call `verify_contract` before
  claiming done. See [docs/integrations.md](docs/integrations.md).
- **GitHub Action**: `uses: Linus995/receiptgate@main` with a contract path —
  PRs from agents must carry a passing receipt.
- **Stop hooks**: block Claude Code / Codex from ending a turn until the
  contract passes. Examples in `integrations/`.
- **Ledger**: append-only, hash-chained JSONL receipts. Tamper-evident:
  edit a past receipt and `receiptgate ledger` catches it.

## Design rules

1. **The contract is not the agent's.** Humans/CI own it; agents satisfy it.
2. **Fail closed.** Missing file, timeout, error — all fail, never skip.
3. **Evidence, hashed.** Every check records hashes of what it observed.
4. **No LLM judge.** Deterministic checks only; a model grading a model is
   how fake "done" happens in the first place.

Threat model and limits: [docs/threat-model.md](docs/threat-model.md).
Contract spec: [docs/contract-spec.md](docs/contract-spec.md).

## Roadmap

- [ ] YAML contracts
- [ ] Screenshot/image dimension + OCR-contains checks
- [ ] API checks with auth headers from env (never from the contract file)
- [ ] Signed receipts (Ed25519) for multi-agent pipelines
- [ ] `receiptgate watch` for long-running autonomous jobs

Issues and PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT © Linus995
