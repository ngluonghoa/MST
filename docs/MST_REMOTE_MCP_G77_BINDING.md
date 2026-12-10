# G77 §§1314–1323 — residual offline MCP state binding

This candidate closes ten separate observed code gaps in already-tested offline APIs:
1314 retained session aliases; 1315 equal-but-different primitive types; 1316
standalone registration intent drift; 1317 standalone callback session drift;
1318 standalone refresh lease/request drift; 1319 refresh response chronology;
1320 standalone inventory handle drift; 1321 inventory chronology; 1322 mutated
HTTP envelope consumption; 1323 mutable equal-valued read wire.

Each functional commit has a dedicated regression module. No new provider,
network dispatch, credential acquisition, source-rights claim, cache publish,
trade or release authority. The pins are process-local checks, not hostile-process
protection, secure erasure, durable CAS or trusted time. Original source baseline,
Controller and hosted workflows remain unchanged. Acceptance requires exact
PR and independent main CI, source integrity, original artifacts, guarded
canonical Handoff and atomic Group Receipt. Rollback through protected revert.
