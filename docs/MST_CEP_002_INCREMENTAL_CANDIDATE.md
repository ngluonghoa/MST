# MST-CEP-002 incremental immutable verification candidate

Owner-approved MFX59/60 plan (2026-12-04), MST only. This is a staged candidate,
NOT an approved baseline, acceptance receipt or official CLI replacement.

Baseline creation runs the full live verifier; the operator must independently
verify exact native full audit provenance, canonical four-document revision
readbacks, approved intervening main changes and protected source identity.
A digest only verifies bytes; it is not approval. The future approved pin must
be external to the supplied baseline and tied to the exact verifier version.
Never trust a self-provided digest, stale Docs, arbitrary cache or GitHub comment
as proof of authorization. No automatic acceptance or new gate.

Candidate reuses immutable exact SHA commit fields and workflow blob identities.
The original verifier still checks ALL receipt structure, ancestry, PR, run,
job, check-run, publisher status, main and open PR inventory live. Exact prior
receipt prefix, state/activation and historical turn list must match; new suffix
records are fully checked. Any mismatch, missing or malformed evidence invokes
the original full audit, and full-audit failure propagates. This is incremental
immutable evidence reuse, not permission to skip mutable historical checks.

Next: native exact candidate proof with separately verified full baseline,
compare full versus incremental outputs and API counts on same snapshot, test
suffix extension/rewritten receipt, changed CI, main and Docs drift, then guarded
promotion only after full QA, independent Main CI and canonical acceptance.
Existing --hosted-full command and all workflows remain unchanged. No functional
credit, no MFX, no schedule or background task.
