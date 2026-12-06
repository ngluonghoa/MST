# Hosted incremental verification integration (engineering; no functional credit)

Proposed protected integration of the owner-approved incremental and bounded
GET retry work. Not accepted until exact PR and independent Main Foundation
CI, current native audit, official guarded Docs and Ledger reconciliation.

The owner-only Issue #214 comment `MST-CEP-002 AUDIT REQUEST` retains its
exact authorization, repository, branch and event guards. It selects the
pinned incremental runtime, which revalidates the original native baseline
artifact against the independently reviewed, source-pinned evidence. All
mutable PR/CI/receipt and main checks remain live; original full audit is the
fallback when review, artifact, verifier or receipt-prefix evidence is invalid.
Manual workflow dispatch on main also offers explicit `mode: full`.
The historical push-only proof path remains full. Existing local
`python -m scripts.mst_cep002_batch --issue 214 --hosted-full` is unchanged.

Artifacts retain the `mst-hosted-audit.json` payload. Explicit full requests
retain the historical `mst-cep002-full-audit-RUN-ATTEMPT` artifact name;
incremental requests use `mst-cep002-audit-RUN-ATTEMPT` and consumers must
read the actual audit_mode, including FULL_LIVE_GITHUB_FALLBACK. The report
is never acceptance authority, nor is an exit code a turn-end permission.
No schedules or new governance gates. Baseline expiration automatically
uses full audit; refreshing the pin requires independent native/Docs evidence
and a protected update, not self-trust.

Native proof: baseline 47520893005; comparison 47522633786 (1059 vs 714
core requests, exact semantic parity); runtime 47523896485 (93 controller
tests, 714 core requests + 6 provenance GETs + one artifact download).
Original review pin 35d8ce39297dfdd84cb02279a7ce7a7a564c1a1314caf5d106107b8e3be8616c.
Review artifact metadata and original bytes verified separately. Measured
request-count savings are not a wall-clock SLA. Foundation workflow and
product source remain unchanged. Rollback is a protected revert PR with
normal CI; explicit full audit remains available throughout.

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
