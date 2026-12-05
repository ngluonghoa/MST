# MST-CEP-002 — foreground Batch Execution Controller

Owner approved 2026-11-29 ICT. Supplements, not replaces, MST-CEP-001 and MST-CEP-001-BATCH, PR-001,
exact PR CI, guarded squash, independent main CI and revision-guarded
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
authorization: inspect intervening commits against owner-approved governance scope. Drive receipts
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

## Mandatory per-turn gate (owner approved 2026-11-29)

Current Project Instructions require at least ten NEW eligible functional
checkpoints in each execution turn, or all objectively remaining work if fewer
than ten. Inherited batch progress cannot reduce this target; no maximum.
Continue eligible work, not stop after individual PR/CI/merge/checkpoint or
merely reaching the target. Governance-only work receives no functional credit.

Before any new functional checkpoint, verify the active ledger and append a
unique MST-CEP-002 TURN START comment with one fenced JSON object:
batch_id, turn_id (unique operator-attested identifier), start_completed (exact
verified preceding receipt count), remaining_scope (null normally; integer 0–9
only for demonstrably finite total remaining functional scope), scope_ref
(null normally; exact Handoff evidence for a finite scope). Remaining to reach
BCG is NOT remaining functional scope. Reject reuse and unreconciled earlier
turns; no backdated starts. Legacy receipts remain valid.

Run python -m scripts.mst_cep002_batch --issue 214 --turn-id CURRENT_ID or
equivalent foreground connector audit. completed is cumulative verified receipts;
completed_in_turn is count minus start_completed; turn_target is normally 10.
A finite short scope requires independent review of actual exhaustion
(SHORT_SCOPE_REVIEW_REQUIRED), not automatic PASS or reduced BCG target.
No current turn evidence means PRE-END NOT_MET. Historical batch-only verify
is not permission to end a turn.

Before ending re-read receipts, main, CI, Handoff, BCG, turn_gate and PRE-END
and assess all remaining eligible work. Append a MST-CEP-002 TURN END comment
with batch_id, turn_id, completed_in_turn, batch_completed, turn_target,
reason (actual observed stop reason), next_checkpoint (sequential ID),
scope_exhausted (boolean operator attestation). Counts must match chronological
ledger evidence; end report never authorizes closure. Reconcile interrupted
turns using real evidence before another start, without inventing a cause.
No new receipt after an end without a new start. Chat boundary, finite scope,
reason and Drive readback are operator attestations, not independently verified
by software. Issue comments remain editable; no automatic execution or closure.
No MFX, workflow, cache, provider, ruleset or background changes.

Migration boundary is pinned to the four previously verified §508–511 receipt identities in MST-508-001. No additional pre-registration receipt is accepted, including for new batches; existing legacy receipt evidence is still fully revalidated. A documented short-scope exception can only lead to independent scope and PRE-END review when BCG and the original gates are also met; never an automatic PASS or closure.

## Exact native check pagination (owner approved 2026-11-29)

Read-only MFX PR #299 (squash b5ab59f1d447e195691d5fe856b364bf9b28fce0) provides duplicate job-ID rejection and bounded native check-run pagination. MST verifies unique exact CI job IDs, looks up only those IDs across up to 100 pages of 100 checks each, rejects malformed pages and duplicate matching IDs encountered, and fails closed when any expected check is missing. Other workflows sharing a commit do not count. Preserve exact check name, SHA, run, app, conclusion and job URL; require exact publisher run pointer for new commits. The existing six pinned legacy main SHAs retain their three-job format but now use the same uniqueness and pagination checks. Per-turn gates, four legacy receipt identities, BCG and PRE-END remain unchanged. No ledger reset, workflow, trading or MFX change. The bound is a safety limit on evidence retrieval, not a checkpoint limit. Five additional synthetic regression methods cover duplicate jobs/checks, page shape, pagination of both evidence formats, and bounded failure. Existing full CI remains mandatory.

## Owner-directed retirement (2026-12-01 ICT)

The cooperative chat Single Writer and Controller Handover from PR #234 are retired upon acceptance of this governance change. Owner confirmed MST37 fully stopped; epoch 14 had no pending operation. The state-only branch and CAS probe remain historical; do not consult or mutate them in new execution. No lease, fencing, admission, durable intent reservation or writer-state CAS is required after retirement. Reconcile the inherited turn, current main, PR and ledger before continuing; do not run competing implementation chats. Retain exact PR and independent main CI, revision-guarded Docs edits/readback, non-forced branch updates, existing cache concurrency and archive integrity gates. Preserve Batch MST-508-001, ledger #214, all receipts, BCG and per-turn/PRE-END requirements. Governance earns zero functional credit. MST only; no MFX, cache, source, schedule or release changes.


## Batch-native pilot — owner approved 2026-12-01 ICT
After governance PR exact CI, squash, independent main CI and four active canonical
revision-guarded readbacks, append one MST-CEP-002 BATCH NATIVE START comment
with fenced JSON {batch_id,start_completed,governance_merge,governance_main_run,approval}.
The historical per-turn rules above apply only before this marker. No reset:
Preserve every existing contiguous legacy receipt in #214 MST-508-001; at activation reconcile the actual latest checkpoint and use its successor. §555 (48) is the minimum inherited boundary, not a reset point. The governance merge
earns zero functional credit. No Single Writer or chat lease is reinstated.

Implement at least ten genuinely eligible consecutive checkpoints per group
(or document actual smaller eligible scope/blocked dependency); no maximum
and no invented padding. Each checkpoint has its own nonempty linear commit
named §<number> ..., regression tests and reviewable scope. Preserve exact
commit SHAs and test references in the PR description and group receipt.
Stage and resume the same group across chat boundaries without partial credit.
Run one full PR CI, guarded squash of the exact head onto its exact base, one
independent main push CI, exact native status verification and one revision-
guarded four-active-document update/readback for the group. A group is accepted
atomically; no individual credit before all evidence is complete.
For rollback, identify original PR commits and dependencies; prepare a reviewed
inverse patch on current main, test and use the same CI protections. A squash
does not guarantee independent reversibility of dependent checkpoints.

Append one MST-CEP-002 GROUP RECEIPT comment (one fenced JSON block):
{batch_id,record:{pr,pr_run,main_run,merge,handoff_receipt,short_scope_reason,
checkpoints:[{checkpoint,commit,tests:[test reference,...]},...]}}.
short_scope_reason must be null for >=10; below ten requires actual smaller
scope/blocker and independent review. The verifier counts unique checkpoint
numbers, shares CI identities only within a single verified group, checks linear
nonempty commit ancestry and exact final PR head, and rejects reused PR/run/merge
identities across groups. Test references and Handoff remain operator-attested;
full CI must actually discover and pass each checkpoint's regression tests.
Existing exact CI and protected main rules unchanged. Historical receipts and
historical TURN START/END are retained; no new mandatory per-chat registration.
BCG retains cumulative target and additionally requires accepted group evidence;
PRE-END checks integrity, pending/resumable group, remaining approved scope and
actual blockers. A pending group is not accepted; record branch/head, checkpoint
range, CI state and continuation, not false PASS. No hard per-chat gate; foreground
continues whenever feasible. No automated closure, scheduling or background task.
Three functional-turn pilot: record accepted checkpoint count, staged count,
elapsed time, accepted checkpoints per elapsed minute and blockers; compare
against legacy baseline, report actual rather than promised throughput.
No MFX, source, provider, cache, broker, release, schedule or background changes authorized.

## PRE-END consistency-only — owner approved 2026-12-01 ICT

Active in Batch-native mode only, after this governance PR's exact acceptance.
The former all-open-PR/BCG preliminary closure predicate and mandatory per-turn
closure rules above are historical, not active native PRE-END conditions.
BCG and atomic group acceptance continue unchanged; every accepted receipt
still requires exact PR and independent main CI, squash parent/tree, verified
linear checkpoint commits, unique identities and revision-guarded Handoff.
Do not repeat these as an independent PRE-END eligibility predicate.

Native PRE-END REVIEW_REQUIRED means a verified ledger snapshot is available
for the operator's consistency review; it is independent of BCG and never
permission to stop. The controller inventories open PR identities (PR/head/base)
and separates only the nine owner-approved historical drafts #8, #17–20,
#22–25 while they remain drafts. Other drafts and reactivated PRs remain
visible. These inventories are informational, not new acceptance gates.
The current main and last verified ledger main are both exposed; main ahead
requires reconciliation of the actual intervening authorized changes or
pending merge, never automatic functional credit. Ancestry mismatch or
unverifiable evidence fails closed. Do not close or merge parked drafts just
to make PRE-END appear satisfied.

Use the existing Handoff and Ledger, no extra mandatory form or turn receipt:
reconcile accepted count and next sequential checkpoint, staged/unaccepted
checkpoint range and exact branch/PR/head/CI (or actual absence), any main
delta, and current guarded Handoff evidence. If compelled to stop, record the
actual blocker and exact next action; otherwise continue eligible work.
Report CONSISTENT only after this operator review, or INCONSISTENT/UNVERIFIED
with actual missing/mismatched evidence. An accurately saved failed/pending
group can be consistent without being accepted. No automatic closure, no
per-chat minimum, no Single Writer/Handover, no background execution.
The software cannot independently attest Docs, remaining scope or stop reason.
Governance receives zero functional credit. No new workflow, source/cache,
ruleset, trading, release or MFX changes.

## Hosted-first operational policy — owner approved 2026-12-06 ICT

DEC-MST-HOSTED-FIRST-002 is active in the canonical MST Master Handoff and
supersedes all earlier mandatory or conditional local Controller invocation.
Use the existing exact owner-only Ledger #214 comment
`MST-CEP-002 AUDIT REQUEST` for a fresh current-snapshot native audit when
no verified matching audit or eligible in-flight request exists. Approved
incremental runtime is the default; explicit full and automatic full fallback
remain intact. If the owner comment route is unavailable, use authorized native
manual dispatch where possible, otherwise equivalent live Connector Audit.
Do not attempt, install or troubleshoot a local CLI as an operational
prerequisite, fallback or gate. Missing local tooling is not a blocker.
The Controller module, CLI entrypoint, hosted workflow and tests remain intact;
optional developer-local tests are not operational audit evidence. Verify exact
native event, SHA/tree, run/attempt/jobs/logs/artifacts and current mutable
receipt/PR/CI evidence; independently verify revision-guarded canonical Docs.
Preserve Batch-native receipts, QA, protected main, BCG, consistency-only PRE-END
and measurement-only per-turn gate. No audit or gate is permission to stop.
No new governance gate, background task, functional credit or MFX change.
