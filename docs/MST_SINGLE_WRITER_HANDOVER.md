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
