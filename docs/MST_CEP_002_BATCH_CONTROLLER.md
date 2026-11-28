# MST-CEP-002 — foreground Batch Execution Controller

Owner approved 2026-11-29 ICT. Supplements, not replaces, MST-CEP-001 and MST-CEP-001-BATCH, PR-001,
single writer, exact PR CI, guarded squash, independent main CI and revision-guarded
Handoff readback. No automatic execution, schedule, vendor contact or release authority.

Active ledger: https://github.com/ngluonghoa/MST/issues/214 (§508 onward, target 10).
Initial body is immutable by policy; append exactly one structured receipt comment after
all checkpoint gates and Handoff readback. Never reset on chat handover. Checkpoint
numbers are independent of GitHub issue/PR numbers. Governance PRs do not count.
At batch start reserve at least ten consecutive eligible checkpoint IDs where justified;
do not invent functionality to fill slots. If fewer eligible, document actual exhausted
scope or hard blocker; do not lower the numeric target or claim BCG PASS.

After each eligible checkpoint, comment beginning exactly with MST-CEP-002 RECEIPT
followed by a fenced JSON block with batch_id and record. Record fields: checkpoint
(integer), pr, pr_run, main_run (integer GitHub IDs), merge (40-character SHA),
handoff_receipt (nonempty operator attestation identifying verified Docs revisions).
Never append a receipt for pending CI, partial merge, or missing readback.

Read-only foreground verifier: python -m scripts.mst_cep002_batch --issue 214
(GitHub-hosted authorized foreground environment; GH_TOKEN or GITHUB_TOKEN read-only
if required). Exit 1 means continue or report real blocker, 2 means evidence unverifiable,
0 means numeric and preliminary PRE-END review eligible, NOT permission to close.
Existing full CI discovers synthetic tests; no new workflow or scheduled task.
Verifier re-fetches exact PR/head CI, squash parent/tree, independent push run,
all three exact native Foundation CI jobs and their matching GitHub check-run IDs, ancestry, current main and open PR state. The count is derived,
not manually supplied. Ancestry across governance changes does not prove their
authorization: inspect intervening commits under single-writer rules. Drive receipts
are operator attestations, not live independent Docs API verification. Issue bodies
and comments are editable by GitHub users with permission; ledger is append-only
by policy, not tamper-proof. No automatic closure. Re-read ledger and main at PRE-END,
verify CAS Handoff receipts against Docs, no unfinished work, and independently assess
remaining eligible work. Under 10, continue foreground whenever possible; if forced
to stop, leave OPEN and report count/target, actual blocker and next checkpoint.
Never treat the minimum as a maximum. No program can override ChatGPT turn limits or
force the assistant to continue; this verifier prevents a false software PASS, not
a forced chat termination. In connector-only chat, read the same issue/PR/run/commit
and Docs evidence directly if CLI execution is unavailable; label that a connector audit.

Transport: fixed api.github.com HTTPS connection, GET-only, no redirects; non-200 fails closed. Source: MFX PR #293 squash d59dc71a39ed5b177581eeea8cee3f4efd40eff0. MST uses scripts/ (existing CI lint surface) and exact native Foundation CI job/check-run evidence in place of MFX's custom commit status. Ten synthetic regression methods. No CI workflow change.

Historical drafts #8, #17–20, #22–25 are preserved, not silently merged or closed. As in MFX, any open PR blocks preliminary PRE-END readiness; the operator must explicitly resolve or obtain an approved governance disposition for these parked drafts. They do not prevent continuation of the active functional batch. No draft receives checkpoint credit.
