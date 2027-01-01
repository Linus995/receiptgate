# Agent Skills

Production-minded skills for AI coding agents (Codex, Claude Code, OpenCode
and other SKILL.md-compatible tools), maintained alongside
[ReceiptGate](https://github.com/Linus995/receiptgate). Theme: agent
reliability and maintainer workflows — the unglamorous work that decides
whether autonomous agents can be trusted.

| Skill | What it does |
|---|---|
| [done-verification](done-verification/SKILL.md) | Prove a task is done with evidence before claiming completion |
| [issue-triage](issue-triage/SKILL.md) | Reproduce, dedupe, label, and answer GitHub issues like a maintainer |
| [pr-review](pr-review/SKILL.md) | Evidence-based PR review; claims checked against the diff |
| [release-notes](release-notes/SKILL.md) | Release notes and changelog from git history, verified links |
| [repo-health-audit](repo-health-audit/SKILL.md) | Maintainer-health audit with numbers, not vibes |
| [skill-security-audit](skill-security-audit/SKILL.md) | Scan third-party skills for injection and dangerous commands before installing |

Install: copy a skill folder into your agent's skills directory
(e.g. `~/.codex/skills/` or `~/.claude/skills/`).

Contributions welcome — a skill must state its trigger, workflow, and
guardrails, and must not instruct the agent to hide actions from the user.
