# Multi-scenario measured-load diagnostic — 2026-12-05 ICT

No dispatch, engineering acceptance, or functional checkpoint authority. Historical scenario replay is not observed runner execution. Inputs are exact 18 prior artifact ZIPs (native runs 47481801625 / 47481801752) and 8 independent Main ZIPs (47496181681: 15923801132,15923735903,15923675268,15923641498,15923132515,15922929766,15922803418,15922468474). Foreground Python verified native hashes, CRC, exact inventory/identity, outcomes and raw SQLite arc union against serial oracle, 4081 occurrences/919 modules per version. Preserve seven whole-module cohorts. Timing weights are summed occurrence seconds by module, rounded to integer ms with min 1. Train on serial/static/rolling only, score independent main as holdout; refit includes main but is in-sample only. Use exact integer/rational normalized worst-scenario score. Do not treat historical module time as invariant under fixture locality or CPU contention. No outer-runner speed claim.

| Python | layout | prior model on main (s) | holdout-fit model on main (s) | all-scenario refit on main (s) |
|---|---|---:|---:|---:|
|3.11|4x1|1467.570|1472.417|1368.305|
|3.11|6x1|990.415|923.817|923.817|
|3.11|8x1 or ideal 4x2|754.214|755.813|710.575|
|3.12|4x1|1130.693|1118.224|1118.224|
|3.12|6x1|766.046|827.212|817.381|
|3.12|8x1 or ideal 4x2|627.006|655.491|655.491|

Training digest 3.11 eb0eb43d8d5aa78eb9d0c74dc091811e9390a87083bfb74423baf4bee6c8b7fa; 3.12 1305487d1d33a8a9f31d9566647b13e789c10d3c3e714a1c8408c172f800e444. All-scenario digest 3.11 1285c58c1b5600df8d44e0b2a124868c3944acfcecdef9037a2e7b8f258afb5d; 3.12 24f56109d5a3663218fed37037a769dc68e815ea26fd38447f58cd3f3728b343. Six holdout plans do not uniformly improve; 3.12 six/eight regress. Do not promote this model automatically. Keep paired benchmark exact current checkout frozen; compare real same-runner timings and parity first, then use measured rebalancing only where it proves an advantage. 18/18 diagnostic unit tests on local Python3.13.5 (15 existing+3 new), no native full test claim. No MFX change.
