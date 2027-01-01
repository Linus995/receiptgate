---
name: done-verification
description: Verify an agent task is actually done before claiming completion. Use when finishing any task with observable deliverables — code, files, posts, deploys, data — especially long-running or autonomous work.
---

# Done Verification

An agent saying "done" is a claim, not evidence. Before reporting completion:

1. List the deliverables the task promised (files, URLs, test results, records).
2. Write or reuse a contract declaring what must be true for each deliverable.
   Prefer [ReceiptGate](https://github.com/Linus995/receiptgate):
   `receiptgate verify contract.json --ledger receipts.jsonl`
3. Check freshness: today's artifact, not yesterday's leftover.
4. Check side effects at the destination (the live URL, the posted record),
   not just local state.
5. If any check fails, the task is not done. Fix it or report the failure
   with the receipt — never soften a failed check into "mostly done".
6. Paste the receipt (or its hash) in the completion report.

Never edit the contract to make it pass. If a clause is wrong, stop and ask
the contract owner.
