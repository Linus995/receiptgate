# Contract spec

A contract is a JSON object owned by the human or CI — never by the agent
being checked.

```json
{
  "task": "human-readable task name",
  "checks": [ { "type": "...", "name": "optional label", ... } ]
}
```

## Check types

### command
`run` (required, shell), `expect_exit` (default 0), `stdout_contains`,
`timeout` seconds (default 120). Output is hashed into the receipt.

### file
`path` (required, relative to cwd), `min_bytes`, `sha256`, `contains`,
`fresh_within_seconds` — the anti-stale-artifact clause: yesterday's output
does not prove today's task.

### http
`url` (required), `expect_status` (default 200), `body_contains`,
`timeout` (default 30). Body is hashed. For authenticated endpoints, wait
for the env-header support on the roadmap; never put secrets in contracts.

### git_scope
`allowed_paths` (required list of files or directory prefixes). Any changed
path outside the list fails the gate.

### json_field
`path`, `field` (dotted, numeric segments index lists), then `equals`
or `min`.

## Receipts

`verify` emits a receipt: task, timestamp, per-check result + evidence
hashes, overall pass/fail, and a `receipt_hash`. With `--ledger`, receipts
append to a hash-chained JSONL file; `receiptgate ledger <file>` replays
the chain and detects edits.
