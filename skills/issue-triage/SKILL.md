---
name: issue-triage
description: Triage GitHub issues like a maintainer — reproduce, dedupe, label, and draft a response. Use when processing new issues or cleaning an issue backlog.
---

# Issue Triage

For each issue, in order:

1. **Classify**: bug / feature / question / docs / duplicate / spam.
2. **Dedupe first**: search open and closed issues for the same symptom and
   error text before writing anything.
3. **Reproduce**: for bugs, run the reporter's steps or the smallest
   equivalent. Record exact version, OS, command, and output. "Cannot
   reproduce" needs the environment you tried in.
4. **Label**: apply the repo's existing labels only; never invent a taxonomy
   mid-triage.
5. **Respond with evidence**: what you checked, what happened, what is
   needed next (info, fix, or decision) and from whom.
6. **Never close on a guess.** Close as duplicate only with a link to the
   canonical issue; close as fixed only with the fixing commit/release.

Batch rule: finish one issue's evidence before opening the next; a triage
pass that touches everything and verifies nothing is worse than none.
