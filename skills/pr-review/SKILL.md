---
name: pr-review
description: Evidence-based pull request review for maintainers. Use when reviewing PRs, especially agent-authored ones — scope, tests, and claims checked against the diff.
---

# PR Review

Review the diff, not the description. Agent-authored PRs routinely claim
more than they change.

1. **Scope**: list changed files. Flag drive-by edits outside the stated
   purpose; they hide regressions and bloat review.
2. **Claims vs diff**: every claim in the PR body ("fixes X", "adds tests",
   "no behavior change") must be visible in the diff. Quote the hunk or
   mark the claim unverified.
3. **Tests**: new behavior needs a failing-before/passing-after test.
   Check CI actually ran the relevant suite, not just a green badge.
4. **Risk scan**: auth, payments, migrations, deletions, dependency bumps,
   generated files, secrets in fixtures.
5. **Verdict format**: blocking issues first (file:line + why), then
   non-blocking suggestions, then what you verified yourself.
6. Approve only what you could defend if it broke production tonight.
