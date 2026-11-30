# Task 18 — Controlled repository consolidation

**30 November 2026 · CONSOLIDATED — PRODUCTION UNCHANGED**

GitHub `main` and the permanent local checkout are both at `360030278eefc89fbf54b71ed885b46a2dcdca34`. The [Task 17 localhost demo](http://localhost:3003/demo) remains available on its original process and targets stable Stage B Production. The port 3000 process also continued running.

## Repository and source parity

| Reference | Verified SHA |
| --- | --- |
| Previous GitHub main | `931a9c7d619edbfabee3ebfc5157af203fdb945e` |
| Accepted Task 17 | `3c351021f36b1f1ea258490a01bcfd1fb6457894` |
| Accepted Stage B report | `a2a9d20b70f3b1a50729f95ddf4d979cf8c9e57f` |
| Merge parents | `871d8d2fc9526a5c922632928ffcd2a712390353` and `0f584e5446ba0f1c91a82e10cc464997ce6227b2` |
| Integrated GitHub and local main | `360030278eefc89fbf54b71ed885b46a2dcdca34` |

Task 17 was 21 commits ahead of the previous main with no commits behind. The R3 merge added 45 accepted reference files under the Phase 4 prompts and reports, including the reference Docker assets. It had no conflicts or embedded credentials found in the merged references. Application source is identical to the accepted Task 17 tree. The relay still uses `https://maasai-mdc-v1.vercel.app` for all MDC operations.

The Stage B deployment's 204 uploaded source digests matched the verified Stage A archive from `ff025fd7b0b9d411cabd7a08f78362767562f6ee`, SHA-256 `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308`. The Vercel-generated `out/python` metadata was excluded. The same inputs match Git at all 204 paths, with 25 raw matches and 179 exact matches after reproducing the Windows CRLF packaging. The runtime files are Git-identical to the Stage A commit. Task 17's 98 passing frontend tests and build cover the same frontend source.

## Deployment gate and Production checks

The authenticated Vercel project API returned no Git link, Production Git branch or deploy hooks for `mdc19/maasai-mdc-v1` (`prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`). The team had no matching linked repository, Origin connections, Vercel webhooks or external integration configurations. The authenticated GitHub repository admin API returned zero webhooks, Actions workflows, workflow runs, environments, commit checks and branch rules. The incoming trees contained no deployment workflow definitions, and the local repository had no pre-push hook. GitHub reported main unprotected. A fresh fetch confirmed the expected main tip immediately before the ordinary fast-forward push. Vercel listed zero deployment creations after the integration and main pushes during verification.

| Verified before and after | Result |
| --- | --- |
| Both stable Production aliases | `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` resolved to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` with the same build timestamps. The secondary alias returned 401 anonymously. |
| Fallback deployments | R3 `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` and R2 `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` remained Ready. |
| Health and filters | HTTP 200, contract 1.0 and eight certification codes. |
| Strict Spur gear Module 4 | HTTP 200 with `precision_works_gears` and `tasowheel_precision_gears`, with no fallback warnings. |
| Lenient Steel + Titanium | HTTP 200 with `precipart_precision_gears`, `precision_works_gears` and `tasowheel_precision_gears`, with no fallback warnings. |

These checks used the current shared catalogue and did not write records. [Sanitized verification evidence](assets/task18-repository-consolidation/verification.json)

## Permanent checkout and demo

A Git dry run found no overlap between incoming paths and the five local changes. A normal branch switch with ignored-file overwrite protection carried forward the three tracked edits, untracked TAU logo and untracked incident report. The working patch, index, five file fingerprints, ignored frontend configuration and both stash references matched before and after. The existing dependency directory was retained.

Port 3000 kept PID 6308. Port 3003 kept PID 26520 and served `/demo` with HTTP 200 after the switch. Its anonymous relay request returned the expected 401. The running Task 17 checkout remains at `3c35102`, with the stable Stage B relay pin and the previously verified signed-in workflows. A permanent port 3000 demo switch remains deferred. Hosted frontend release still requires the exact Keycloak configuration described in the Task 17 report.

This completion report and evidence are a documentation-only follow-up on the Task 18 branch. GitHub and local main point to the integration commit above.
