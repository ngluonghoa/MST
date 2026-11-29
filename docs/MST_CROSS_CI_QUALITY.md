# MST cross-CI quality parity (MFX36 owner-approved)
MFX reference main 18a0ebd892cae32d2aeed14bbe6668e026ef36ad, read-only.
This is governance only, not a functional checkpoint or trade/data authorization.

- Full package mypy --strict on Python 3.11 target, pinned mypy 1.18.2.
  Frozen baseline b647f16b9ed71b2c54c4078550c4f74327a594eb; compare exact path/diagnostic multisets (line relocation does not create debt).
  Fail on added diagnostics, malformed tool output or nonzero errors in replay, causal, market_data.
  Legacy debt, if any, remains explicit in the receipt; full zero-error status is not inferred from non-regression.
- Pinned Hypothesis 6.142.4, four shrinkable properties, 128 examples per property, deterministic, both Python versions.
- Stateful fuzz: 8 fixed seeds × 32 operations and 8 × 32 malformed-candle scenarios, independent integer model.
  This is bounded deterministic fuzz, not coverage-guided fuzzing.
- Nine targeted source mutants in ephemeral CI copy; control must pass, each mutant must produce a single assertion failure.
  Import/infra errors never count as kills; not a full-package mutation score.
- Preserve existing job names, publisher/diagnostic dependencies, H2/H3, coverage floors, wheel parity and security scans.
  CI-only tools, no production source, cache, provider, scheduler or MFX changes.
- Future work: eliminate measured legacy typing debt and expand mutation/property/fuzz scope with real evidence; no invented project-wide adequacy.

Mandatory suite inventory verifies all six exact test methods, fixed profile/seeds/budget, actual run count and no skips/expected failures. Three independent guard regressions cover incomplete mypy output, diagnostic multiplicity and drift in scope/budget.
