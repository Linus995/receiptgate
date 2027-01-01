# Contributing

ReceiptGate's value is that it cannot be talked into passing. Contributions
must preserve that.

## Ground rules

- **Fail closed, always.** New checks fail on error/timeout/missing input.
  A check that skips itself is a hole.
- **No LLM judges.** Deterministic, observable evidence only.
- **Contracts never hold secrets.** Auth material comes from the
  environment at verify time, never from the contract file.
- **Evidence is hashed.** New check types record what they observed.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m receiptgate verify examples/self-check.contract.json
```

Every new check type needs a passing test, a failing test, and a
false-"done" test (the agent claims it; reality disagrees).
