# Parallel QA and dependency cache follow-up (candidate)

Owner-approved V2 continuation. The existing full split template was compared
against exact accepted Foundation blob 1470e1fb11ab7bb91cb3f7f3a1726af70e63b870.
Regression, reproducible wheel and engineering contract job blocks are
identical. Original aggregate unittest has eight steps; split early QA has
five, late aggregate six, with exactly three repeated checkout/setup/install
steps. All eight original step blocks preserved byte-for-byte. Late aggregate
depends on both regression and early QA. Diagnostic template omits main
publisher/diagnosis intentionally; official promotion MUST preserve them and
add exact version-aware Controller schema tests before any cutover.

Native same-runner probe runs property/fuzz and compile exactly in three
isolated virtualenvs per Python. Compare cold pip cache, warmed same cache
and fresh cold cache, verify pip check and exact installed version inventory.
Only temporary package download cache, no persistent GitHub cache, no test
result caching, no change to current dependency resolution/security gates.
Compare actual job duration, queue and runner overhead before deciding
whether to run full split QA comparison or to promote. Previous early suite
and compile measured only 2-3 seconds, so benefit may be very small.
The diagnostic cannot replace full Foundation acceptance or establish
cross-run cache trust. Official workflows, main and QA unchanged.
