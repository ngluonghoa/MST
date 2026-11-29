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
