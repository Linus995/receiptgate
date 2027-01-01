# Integrations

## MCP (Codex / Claude Code / OpenCode / Cursor)

```json
{
  "mcpServers": {
    "receiptgate": { "command": "receiptgate", "args": ["mcp"] }
  }
}
```

The agent calls `verify_contract` with the contract before claiming done.
`isError: true` means not done — the receipt says which clause failed.

## GitHub Action

```yaml
- uses: Linus995/receiptgate@main
  with:
    contract: receiptgate.contract.json
```

## Stop hooks

See `integrations/claude-code-stop-hook.sh`. The hook runs the contract
when the agent tries to end its turn; a failing gate sends the agent back
to work with the receipt as feedback.

## AGENTS.md / CLAUDE.md snippet

```md
## Definition of done
A task is done only when `receiptgate verify receiptgate.contract.json`
exits 0. Paste the receipt in your final message. Never edit the contract
to make it pass; if a clause is wrong, stop and ask.
```
