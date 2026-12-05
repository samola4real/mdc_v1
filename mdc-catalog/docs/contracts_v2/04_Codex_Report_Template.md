# Task [ID] — Execution report template
**State:** NOT STARTED / COMPLETE / PARTIAL / BLOCKED (select actual)

## Authorization and baseline
- Exact approved task/scope; approved package hashes; baseline origin/main and task start SHA.
- Environment identity (sanitized), effective flags, supported runtime, isolated DB/graph proof.
- Production/deployment status checked read-only if authorized; no secrets.

## Scope and implementation
- Files changed and rationale; public contract differences (none or approved deviation); migrations/check result.
- Evidence preservation, v1 behavior, v2 gate, authoritative sync and compatibility impact.

## Acceptance and regression evidence
| ID | Test module/name and command | Expected | Actual | Status | Evidence path |
|---|---|---|---|---|---|
| | | | | NOT RUN | |

Record exact commands, test counts/pass/fail/skip, baseline comparison, real vs mock DB/Fuseki, test fixture IDs, graph revisions and sanitized request/response evidence. Record cleanup results only for owned isolated fixtures. Do not print tokens, DB URLs, credentials or sensitive provider data.

## Consolidation
- Task branch and implementation commit; reviewed diff; no unrelated changes.
- Verified auto-deploy/CI/hook safety, origin/main ancestry and merge SHA (or exact blocker).
- Permanent checkout HEAD, preservation of local edits/untracked/ignored files/stashes, no unrelated process changes.
- Final report commit and verified remote/local SHAs; no deployment or provider mutation outside authorization.

## Remaining issues and next gate
- Specific failed/skipped/blocked tests, compatibility risks, unresolved release-critical items.
- Actual scope completed, independent review required after task, no next task auto-start.
- For 20E only, separately approved target/artifact/alias/smoke/rollback proof; for 20F only, observed Brave/port 3000 status and frontend tests. Never claim completion without evidence.
