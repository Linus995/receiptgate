# Threat model

## What ReceiptGate stops
- Agents claiming tests passed without running them.
- Stale artifacts passed off as today's output (freshness clause).
- "Published/deployed" claims with nothing live at the URL.
- Scope creep: drive-by edits outside the task's paths.
- Quietly edited history: ledger receipts are hash-chained.

## What it does not stop
- A contract that asks for the wrong thing. Garbage contract, garbage gate.
  Humans own contract quality.
- An agent with write access to the contract or ledger files. Keep both
  outside the agent's writable scope (CI-owned contract, append-only
  ledger location), or the gate is theatre.
- Semantically wrong but mechanically present output. A file can exist,
  be fresh, and still be wrong. Pair ReceiptGate with human/CI review
  for quality; it proves presence and properties, not taste.
- Hash chains are tamper-evident, not tamper-proof. Anyone who can rewrite
  the whole ledger can recompute the chain. Anchor the head hash somewhere
  the agent cannot reach (CI artifact, commit, message) for real assurance.
