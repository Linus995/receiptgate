---
name: release-notes
description: Draft release notes and a changelog entry from git history and merged PRs. Use when cutting a release or updating CHANGELOG.md.
---

# Release Notes

1. Collect the range: `git log <last-tag>..HEAD --oneline`, merged PRs,
   and closed issues referenced by commits.
2. Group by user impact, not by author: Breaking / Added / Fixed / Changed /
   Security / Docs. Drop pure-internal churn unless it affects users.
3. Write each line as what changed for the user, with the PR/issue number.
   Never copy commit subjects verbatim if they are cryptic.
4. Check version consistency: package metadata, changelog heading, tag,
   and README badges must agree before publishing.
5. Call out upgrade actions explicitly (migrations, config renames,
   dropped platform support) at the top, not buried at the bottom.
6. Verify every linked PR/issue exists; a release note with dead links
   reads as unmaintained.
