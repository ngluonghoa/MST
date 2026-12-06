# MST CPU-adaptive V2 dispatch (candidate; not accepted)

Owner-approved MST-only cross-project improvement, MFX #454 is read-only reference.
Base MST #360 merge 6bec796d80c9140638e7153067b2dd01066b79c5; its independent Main CI and canonical acceptance must remain independent.
Keep four outer shards per Python and exact independently rebuilt eight-lane layout.
Only execution concurrency changes: two isolated workers when existing conservative Linux
affinity/ancestor cgroup evidence supports two; otherwise one at a time, including unknown
or fractional CPU limits. No fallback after regression failure. No lane regrouping, omission,
retry, coverage waiver, source/fixture pin change, or Controller/Hosted workflow change.
Outer receipt explicitly records execution_workers, and aggregate recomputes it from the
recorded CPU capacity; existing identity, ordered inventory, outcomes, hashes and raw arc
checks remain mandatory. Historical artifacts remain on their original verifier snapshot.

Candidate qualification: exact native Foundation on this branch (both Python versions),
focused dispatch tests for unknown/limited/capable capacity and non-retry failure, independent
archive review, plus real constrained-runner serial proof before official promotion. Compare
same-source serial/parallel outcomes and context-aware coverage. No speed or acceptance claim.
Preserve #360 independent Main and verifier baseline refresh; no competing production PR
until the prerequisite acceptance is recorded. Nonfunctional engineering, no checkpoint credit.
