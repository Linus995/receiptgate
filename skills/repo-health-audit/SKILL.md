---
name: repo-health-audit
description: Audit an open-source repo's maintainer health — README, license, CI, stale issues, release cadence. Use before applying to maintainer programs, adopting a dependency, or reviving a stale project.
---

# Repo Health Audit

Check and report with evidence (links/counts, not vibes):

- **Front door**: README explains what/why/install in the first screen;
  license present and matches package metadata.
- **CI**: runs on push/PR, currently green, covers supported versions.
- **Responsiveness**: age of oldest unanswered issue; median first response
  on the last 10 issues.
- **Release cadence**: date of last release, releases in the last 6 months,
  changelog kept current.
- **Adoption signals**: stars, forks, downloads, downstream dependents —
  report the numbers and their source, never round up.
- **Risk**: single-maintainer bus factor, archived dependencies, open
  security advisories.

Output: one table (signal / value / verdict) plus the top 3 fixes ranked
by impact. Distinguish "no data" from "bad data".
