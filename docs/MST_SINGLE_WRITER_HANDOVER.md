# MST Single Writer / Controller Handover — phase 1

Owner approved 2026-11-29. Governance PR only; no functional checkpoint credit.
MST only, preserve MST-508-001 and ledger #214. Do not alter MFX or schedule jobs.

## Protocol
A dedicated append-only GitHub control ref mst-writer-control-v1 stores one
strict JSON state. An acquire, renew, begin, finish, release or handover is a
direct-child commit and non-forced compare-and-swap. Concurrent sibling updates
fail closed. Bootstrap once with the actual verified Batch and no owner only
after reconciling the legacy active turn and §524. Do not delete or force-update
the ref. Protect it from non-controller updates before production activation.

A fence binds batch, unique turn owner and increasing epoch. Every mutation
must first reserve a unique operation (including branch/commit/PR/merge,
Handoff CAS, receipt, turn start/end, governance), then execute the exact
mutation, read back its outcome, and finish the reservation. Uncertain outcomes
stay reserved. A pending reservation forbids release, handover and other
operations. Expiry rejects new operations, not ownership; it is not proof
the old ChatGPT turn stopped. No automatic takeover. The old owner may finish
a known in-flight operation and release even after expiration. Controlled
handover requires old owner, no pending operation, and ledger/main/Handoff
readback. Recovery needs actual quiescence and reconciliation evidence;
the strings are attestations, not independently verified platform status.
Use a fresh operation ID for every intent and reconcile ambiguous results
without blind retry. Existing checkpoint evidence gates remain mandatory.

## Activation boundary
This PR implements the transition protocol, injected GitRef CAS adapter and
synthetic regressions. It does NOT initialize a live control ref, transfer
the legacy turn, or enforce permissions on direct GitHub/Google Drive calls.
The adapter requires verified connector bindings: read ref, read JSON at
immutable SHA, create tree/commit, advance ref with expected_sha and force=false.
All actors must use a common foreground mutation gateway, and only that
gateway may hold write credentials, for a true hard single-writer boundary.
The direct connector currently remains independently writable. A preflight
check alone has a time-of-check/time-of-use race; do not call it hard fencing.
Cross-service writes are not atomic. The durable reservation and destination
CAS/idempotency readback are mandatory, but cannot prevent bypass by credentials
outside the gateway. GitHub issue comments lack a native conditional append;
serialize them at the gateway and reconcile uncertain outcomes before retry.
No auto recovery, no background heartbeat, no scheduled workflow, no trading.
Next phases: live isolated CAS contention probe, gateway and destination
enforcement, explicit legacy quiescence and state reconciliation, controlled
activation and independent integration acceptance. Do not claim production
Single Writer until those phases pass. Preserve nine parked historical drafts.

## Isolated live connector CAS probe (2026-11-29)
Branch mst-writer-cas-probe-234 is NOT the production control ref. Two sibling
commits, 0e4f427d06e6cc258483a02499e6d8b66a3e453c and
6309492af6cea699f72e24e9a3a6b42fded8fdf3, share exact parent
0e0d1ff04665af871e99dc2bec42518312851aa1. Two non-forced connector update_ref
calls with that expected parent competed. The first returned success; the
second returned an opaque connector error, not a classified CAS conflict.
Readback found only the first child. Repeating the stale expected-parent call
also returned an opaque error and left the first child unchanged. Main remained
e8dac0186dc5747636b89cd4e67345a62ddab5b7. This proves the observed isolated
contention scenario did not admit two writes, not a universal or adversarial
fencing guarantee. Retain probe branch as evidence; never merge it.

The foreground gateway primitive now enforces reserve -> exactly one callback
invocation -> destination readback -> finish. Exceptions leave the reservation
open. The fixed-repo HTTPS GitHubControlAPI adapter verifies the direct parent,
non-forced ref update and exact readback, and fails closed on uncertain HTTP
outcomes. It requires an authorized environment to supply a scoped token; no
live control ref was initialized and the REST adapter has synthetic evidence
only. The separate connector CAS probe is not a live test of this REST adapter.
No direct connector permissions have been changed.

Operation IDs are retained in the control state across owner changes and recovery; replay of any used ID is rejected. The isolated probe used the earlier draft state shape, not a production schema or migration anchor. The fixed-repo request transport now rejects non-control HTTP paths and forced ref updates before network access. State growth is explicit; if a future size limit is reached, fail closed and migrate under a separately verified handover, never truncate history or reset the active Batch.

## SW5 cutover preparation (2026-11-29)
The live connector inspection found repository permissions admin=true and
push=true; the only active ruleset #26801439 covers the default branch,
not the control ref. Canonical Handoff metadata shows the connected account
is owner; no separate gateway writer is evidenced. The available connectors
do not expose repository ruleset management or a per-MST revocation of the
connected owner's Drive edit authority. Do not alter global plugin permissions
or other projects. A scope-limited credential-isolated foreground host remains
required. No permission changes attempted.

The new read-only admission assessment covers git refs, PRs, issue comments,
Drive Handoff and control ref separately, plus distinct gateway identity,
ref protection, legacy quiescence, ledger reconciliation and live integration.
Missing evidence is NO_GO; even all verified is REVIEW_REQUIRED, not auto
activation. The new bound gateway removes client-supplied callbacks from
its request surface, uses fixed MST destinations and exact canonical intent
digests in durable reservations. A wrong intent cannot clear a reservation.
Its handlers and admission policy must be bound by a trusted authenticated
host. The earlier generic gateway remains a lower-level library primitive;
never expose it to callers. Only merge, Handoff, receipt and turn markers
are presently typed routes; branch/commit/PR/governance are deliberately
unbound and fail closed until verified handlers exist. Exact checkpoint CI
and revision checks are still the handler's responsibility. No live gateway
deployment or server-side credential isolation is claimed. The state schema
is still pre-activation; no live state migration is required.

The old turn MST32-20261129-continue-519 is still open in #214 with 16 receipts
(5 new), §524 PR #233 merged at e8dac0186dc5747636b89cd4e67345a62ddab5b7,
exact branch/PR/main CI PASS (46224709726/46224715224/46225054912). Handoff
and receipt remain pending. No active CI is not proof of quiescence. Do not
close the old turn, bootstrap live ownership, or credit §524 until reconciled
under a valid writer. PR #234 remains draft until the real boundary is verified.

## Owner decision: cooperative Single Writer (Option A, 2026-11-29)

This decision supersedes the earlier hard-enforcement activation prerequisite
for Option A only. Direct GitHub/Docs credentials remain unchanged; no new
host, service, schedule, OAuth scope or account-level permission change. Hard
enforcement remains separately NO_GO. Cooperative mode serializes compliant
writers, not old chats or direct calls that bypass the protocol. Never claim
platform-level liveness detection or permission isolation.

Canonical control branch:
https://github.com/ngluonghoa/MST/tree/mst-writer-control-v1
Initial immutable state commit f6b10d63ec29cc2cdf2c89c68937d41ef7ed94a9.
State readback and stable ref re-read matched the initial MIGRATION_HOLD
(batch MST-508-001, epoch 1, owner MST32-legacy-migration-hold, deadline 1,
sequence 0, no pending operation). This sentinel is NOT an authorized writer.
No ordinary acquire, renew, release, begin, recover or handover is permitted
from it. No main/Handoff/ledger mutation in the bootstrap. The control ref is
state-only and never merged. Use [skip ci] on control-state commits ONLY;
functional and governance PRs retain exact full CI. No new workflow or schedule.
The earlier isolated probe branch remains evidence only.

### Mandatory foreground entry (connector-only and CLI)

Before any MST mutation, read the control branch SHA, decode the JSON at that
immutable SHA, reread the branch SHA, and verify the active ledger/main/Handoff.
If the ref is missing, changed during read, malformed, has wrong batch or
unreconciled legacy turn, fail closed. If another owner exists, do not write.
An expired lease, no GitHub Actions, or elapsed time is NOT proof of chat stop.
Read-only status is always allowed; never create a second functional writer.

For a normal acquire from owner=null, use a unique turn identifier, increment
epoch and sequence, deadline = trusted current UTC Unix seconds + TTL (max
3600), preserve operation history. Acquire via direct-child state-only commit
and non-forced ref update with expected_sha = observed head. Re-read exact
child SHA and state; only then use the fence (batch, owner, epoch).
Renew before expiry using the same fence; no automatic renewal or heartbeat.

Every mutation (including tree/commit/branch, PR, merge, Handoff, Ledger receipt
and turn markers, governance) must reserve a distinct op ID and canonical
SHA-256 intent digest with the same fence before making exactly one destination
call. Verify destination preconditions (main/head/run SHA, Docs requiredRevisionId,
receipt uniqueness, ledger turn/count), re-read exact outcome, then finish by
CAS with the matching digest, preserving used IDs. Do not run parallel writes
or use direct callbacks outside reservation; reads may be parallel. On ambiguous
error, preserve pending and reconcile before retry. CLI libraries are reference
implementation; connector-only chat must apply equivalent CAS transitions
using create_tree (state-only), create_commit (parent=observed head), update_ref
(expected_sha=observed head, force=false), then readback. No force/delete/reset.
A free lock is not itself permission to skip CEP-002 turn registration.
When done, verify BCG and PRE-END, record accurate turn end if appropriate,
and release only after no pending operation and exact reconciliation. If
interrupting, leave pending/owner as appropriate; never invent completion.

### Legacy cutover and exact next step

The original legacy chat predates the lock, so even a live sentinel cannot
prevent its raw connector calls. Personal-context/status retrieval and GitHub
show no evidence of definitive old-turn termination. No active CI is insufficient.
Obtain explicit owner confirmation that the previous MST32 execution was
stopped, or direct evidence from that execution's terminal completion/handover.
Do not ask for fresh permission for Option A; that decision is already approved.

With confirmation and a fresh readback of ref, main, PR #233, exact CI and
Handoff/ledger state, perform transfer_migration_hold atomically (expected
revision, unique reconciliation owner, new epoch 2, bounded TTL, explicit
quiescence and snapshot attestations). No unowned window. This is a
reconciliation-only entry until legacy turn is closed. Under that fence:
1. Verify §524 exact merged PR and branch/PR/main evidence again; append
   completion to Handoff with requiredRevisionId and read back.
2. Append the one §524 receipt to active legacy turn #214 if still absent,
   preserving chronological credit (16 -> 17; legacy turn 5 -> 6).
3. Record accurate legacy TURN END (6/10 if the above is unchanged, not PASS;
   actual stop reason; next §525). Do not backdate, reset or claim the new
   governance turn earned inherited credit.
4. Review and merge governance PR #234 only after exact CI and predecessor
   closure, then independent main CI and Handoff governance readback.
   No functional receipt for governance.
5. Register a new unique functional turn with exact inherited receipt count;
   continue §525 onward in foreground under a valid fence and existing gates.
If any step changes concurrently or lacks evidence, preserve state and
reconcile, not blindly retry. A live cutover acceptance is still required.

No production acquire has occurred in the initial bootstrap. No background
task, MFX change or provider/cache/trading change.
