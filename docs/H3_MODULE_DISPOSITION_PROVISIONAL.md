# H3 — Provisional whole-module review matrix

This is static prioritization, NOT a human code quality verdict.
KEEP means no threshold breached, NOT error-free. IMPROVE means inspect
before any behavioral refactor. REPLACE and REMOVE are never automatic;
these require separate consumer, migration and rollback evidence.

| Module | Group | LOC | Max branch | Longest function | Consumers | Proposed | Flags |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| __init__ | domain_and_reference | 3 | 0 | 0 | 0 | KEEP | none |
| adaptive_source_router | source_adapter_and_quality | 289 | 27 | 75 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| b1_bos_up503 | domain_and_reference | 139 | 14 | 15 | 3 | KEEP | none |
| b1_bottom500 | domain_and_reference | 173 | 17 | 24 | 4 | KEEP | none |
| b1_confirm504 | domain_and_reference | 137 | 16 | 14 | 3 | KEEP | none |
| b1_decline499 | domain_and_reference | 111 | 9 | 19 | 16 | KEEP | HIGH_FAN_IN |
| b1_entry510 | domain_and_reference | 80 | 10 | 11 | 3 | KEEP | none |
| b1_liquidity513 | domain_and_reference | 50 | 5 | 10 | 3 | KEEP | none |
| b1_major508 | domain_and_reference | 67 | 9 | 21 | 4 | KEEP | none |
| b1_market506 | domain_and_reference | 94 | 14 | 16 | 6 | KEEP | none |
| b1_market507 | domain_and_reference | 53 | 7 | 16 | 7 | KEEP | none |
| b1_portfolio514 | domain_and_reference | 96 | 7 | 14 | 2 | KEEP | none |
| b1_reclaim502 | domain_and_reference | 116 | 16 | 19 | 3 | KEEP | none |
| b1_rf_volume505 | domain_and_reference | 88 | 14 | 17 | 4 | KEEP | none |
| b1_risk509 | domain_and_reference | 121 | 15 | 17 | 5 | KEEP | none |
| b1_session511 | domain_and_reference | 79 | 9 | 18 | 4 | KEEP | none |
| b1_settlement512 | domain_and_reference | 42 | 5 | 10 | 4 | KEEP | none |
| b1_strict515 | domain_and_reference | 185 | 13 | 19 | 2 | KEEP | none |
| b2_confirm519 | domain_and_reference | 156 | 13 | 21 | 4 | KEEP | none |
| b2_context516 | domain_and_reference | 261 | 9 | 18 | 53 | KEEP | HIGH_FAN_IN |
| b2_early518 | domain_and_reference | 104 | 10 | 23 | 3 | KEEP | none |
| b2_entry521 | domain_and_reference | 88 | 15 | 18 | 3 | KEEP | none |
| b2_liquidity524 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b2_portfolio525 | domain_and_reference | 87 | 7 | 17 | 2 | KEEP | none |
| b2_pullback517 | domain_and_reference | 111 | 11 | 17 | 3 | KEEP | none |
| b2_risk520 | domain_and_reference | 153 | 12 | 20 | 5 | KEEP | none |
| b2_session522 | domain_and_reference | 116 | 9 | 16 | 4 | KEEP | none |
| b2_settlement523 | domain_and_reference | 54 | 5 | 10 | 4 | KEEP | none |
| b2_strict526 | domain_and_reference | 174 | 11 | 16 | 2 | KEEP | none |
| b2s2_swing_evidence215 | domain_and_reference | 379 | 33 | 98 | 1 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| b3_bos_up529 | domain_and_reference | 157 | 14 | 23 | 3 | KEEP | none |
| b3_confirm530 | domain_and_reference | 220 | 15 | 19 | 3 | KEEP | none |
| b3_entry532 | domain_and_reference | 88 | 15 | 18 | 3 | KEEP | none |
| b3_false_break528 | domain_and_reference | 139 | 14 | 20 | 3 | KEEP | none |
| b3_liquidity535 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b3_portfolio536 | domain_and_reference | 86 | 7 | 17 | 2 | KEEP | none |
| b3_range527 | domain_and_reference | 112 | 14 | 20 | 5 | KEEP | none |
| b3_risk531 | domain_and_reference | 153 | 12 | 20 | 5 | KEEP | none |
| b3_session533 | domain_and_reference | 140 | 9 | 22 | 4 | IMPROVE | DUPLICATE_AST |
| b3_settlement534 | domain_and_reference | 53 | 5 | 10 | 4 | KEEP | none |
| b3_strict537 | domain_and_reference | 193 | 11 | 17 | 2 | KEEP | none |
| b4_confirm541 | domain_and_reference | 172 | 14 | 21 | 4 | KEEP | none |
| b4_early540 | domain_and_reference | 126 | 14 | 18 | 3 | KEEP | none |
| b4_entry543 | domain_and_reference | 88 | 15 | 18 | 7 | KEEP | none |
| b4_liquidity546 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b4_portfolio547 | domain_and_reference | 86 | 7 | 17 | 2 | KEEP | none |
| b4_pullback539 | domain_and_reference | 139 | 14 | 22 | 3 | KEEP | none |
| b4_risk542 | domain_and_reference | 187 | 15 | 22 | 12 | KEEP | HIGH_FAN_IN |
| b4_session544 | domain_and_reference | 139 | 9 | 22 | 4 | IMPROVE | DUPLICATE_AST |
| b4_settlement545 | domain_and_reference | 53 | 5 | 10 | 4 | KEEP | none |
| b4_strict548 | domain_and_reference | 193 | 11 | 17 | 4 | KEEP | none |
| b4_transition538 | domain_and_reference | 188 | 13 | 20 | 4 | KEEP | none |
| b5_breakout549 | domain_and_reference | 38 | 5 | 13 | 4 | KEEP | none |
| b5_calibration_draft | domain_and_reference | 169 | 16 | 33 | 0 | KEEP | none |
| b5_confirm553 | domain_and_reference | 165 | 14 | 21 | 4 | KEEP | none |
| b5_early551 | domain_and_reference | 115 | 18 | 24 | 3 | KEEP | none |
| b5_entry556 | domain_and_reference | 81 | 15 | 19 | 3 | KEEP | none |
| b5_feature_pack | domain_and_reference | 149 | 28 | 64 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| b5_formula_geometry | domain_and_reference | 624 | 24 | 76 | 2 | IMPROVE | FILE_500_PLUS, HIGH_BRANCH_SCORE |
| b5_liquidity559 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b5_phase_contract | domain_and_reference | 261 | 46 | 117 | 3 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| b5_portfolio560 | domain_and_reference | 86 | 7 | 17 | 2 | KEEP | none |
| b5_retest550 | domain_and_reference | 148 | 13 | 21 | 3 | KEEP | none |
| b5_risk555 | domain_and_reference | 157 | 17 | 24 | 5 | KEEP | none |
| b5_session557 | domain_and_reference | 138 | 9 | 22 | 4 | IMPROVE | DUPLICATE_AST |
| b5_settlement558 | domain_and_reference | 53 | 5 | 10 | 4 | KEEP | none |
| b5_strict561 | domain_and_reference | 217 | 14 | 18 | 4 | KEEP | none |
| b5_support552 | domain_and_reference | 117 | 10 | 17 | 3 | KEEP | none |
| b5_temporal_split_audit | domain_and_reference | 235 | 35 | 91 | 0 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| b5_volume554 | domain_and_reference | 103 | 12 | 20 | 3 | KEEP | none |
| b6_baseline_preview387 | domain_and_reference | 473 | 18 | 49 | 5 | KEEP | none |
| b6_entry564 | domain_and_reference | 81 | 15 | 19 | 3 | KEEP | none |
| b6_liquidity567 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b6_portfolio568 | domain_and_reference | 86 | 7 | 17 | 2 | KEEP | none |
| b6_rf_volume405 | domain_and_reference | 82 | 10 | 19 | 3 | KEEP | none |
| b6_risk563 | domain_and_reference | 179 | 15 | 25 | 5 | IMPROVE | DUPLICATE_AST |
| b6_session565 | domain_and_reference | 149 | 10 | 22 | 4 | KEEP | none |
| b6_settlement566 | domain_and_reference | 53 | 5 | 10 | 4 | KEEP | none |
| b6_strict569 | domain_and_reference | 205 | 26 | 27 | 3 | IMPROVE | HIGH_BRANCH_SCORE |
| b6_volume562 | domain_and_reference | 109 | 12 | 20 | 5 | KEEP | none |
| b7_bound570 | domain_and_reference | 134 | 12 | 25 | 3 | KEEP | none |
| b7_entry573 | domain_and_reference | 81 | 15 | 19 | 3 | KEEP | none |
| b7_liquidity576 | domain_and_reference | 63 | 5 | 10 | 3 | KEEP | none |
| b7_market571 | domain_and_reference | 65 | 10 | 21 | 4 | KEEP | none |
| b7_portfolio577 | domain_and_reference | 86 | 7 | 17 | 2 | KEEP | none |
| b7_risk572 | domain_and_reference | 151 | 15 | 25 | 5 | IMPROVE | DUPLICATE_AST |
| b7_session574 | domain_and_reference | 156 | 10 | 22 | 4 | KEEP | none |
| b7_settlement575 | domain_and_reference | 53 | 5 | 10 | 4 | KEEP | none |
| b7_strict578 | domain_and_reference | 198 | 26 | 27 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| b7_support_preview409 | domain_and_reference | 469 | 16 | 38 | 3 | KEEP | none |
| b8_base_preview415 | domain_and_reference | 497 | 12 | 44 | 2 | KEEP | none |
| b8_causal_execution579 | domain_and_reference | 677 | 25 | 38 | 3 | IMPROVE | FILE_500_PLUS, HIGH_BRANCH_SCORE |
| b8_execution_preview430 | domain_and_reference | 122 | 9 | 20 | 1 | KEEP | none |
| b8_liquidity428 | domain_and_reference | 95 | 10 | 15 | 24 | KEEP | HIGH_FAN_IN |
| b8_mandatory435 | domain_and_reference | 59 | 9 | 14 | 1 | KEEP | none |
| b8_portfolio429 | domain_and_reference | 97 | 11 | 11 | 18 | KEEP | HIGH_FAN_IN |
| b8_price_band426 | domain_and_reference | 82 | 8 | 18 | 17 | KEEP | HIGH_FAN_IN |
| b8_risk_geometry424 | domain_and_reference | 105 | 8 | 17 | 2 | KEEP | none |
| b8_rs_stock434 | domain_and_reference | 64 | 7 | 11 | 1 | KEEP | none |
| b8_settlement427 | domain_and_reference | 75 | 9 | 13 | 17 | KEEP | HIGH_FAN_IN |
| b8_tod_preview432 | domain_and_reference | 67 | 18 | 25 | 1 | KEEP | none |
| backtest | domain_and_reference | 71 | 4 | 23 | 0 | KEEP | none |
| baseline_ui10_runtime379 | domain_and_reference | 159 | 7 | 20 | 1 | KEEP | none |
| c2_fair_source_benchmark | source_adapter_and_quality | 292 | 28 | 41 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| c2_session_probe_readiness | source_adapter_and_quality | 285 | 40 | 56 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| c2_source_capability_audit | source_adapter_and_quality | 371 | 47 | 76 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| cache_fetch_planner | cache_and_persistence | 150 | 30 | 77 | 3 | IMPROVE | HIGH_BRANCH_SCORE |
| cache_snapshot_bundle | cache_and_persistence | 359 | 24 | 61 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| cache_swap_preview | domain_and_reference | 133 | 16 | 47 | 0 | KEEP | none |
| candidate_events591 | domain_and_reference | 437 | 25 | 30 | 3 | IMPROVE | HIGH_BRANCH_SCORE |
| candidate_inventory589 | domain_and_reference | 217 | 19 | 26 | 5 | KEEP | none |
| candidate_rf599 | domain_and_reference | 258 | 8 | 13 | 2 | KEEP | none |
| causal | domain_and_reference | 22 | 4 | 7 | 1 | KEEP | none |
| causal_compression_approach403 | domain_and_reference | 110 | 10 | 19 | 2 | KEEP | none |
| causal_compression_breakout404 | domain_and_reference | 136 | 8 | 29 | 2 | KEEP | none |
| causal_compression_candidate395 | domain_and_reference | 86 | 7 | 27 | 4 | KEEP | none |
| causal_compression_pivot402 | domain_and_reference | 76 | 11 | 30 | 3 | KEEP | none |
| causal_contraction_candidate386 | domain_and_reference | 140 | 10 | 25 | 2 | KEEP | none |
| causal_cross_tf_candidate392 | domain_and_reference | 97 | 10 | 33 | 2 | KEEP | none |
| causal_exhaustion492 | domain_and_reference | 113 | 15 | 24 | 2 | KEEP | none |
| causal_indicators | domain_and_reference | 404 | 18 | 58 | 35 | KEEP | HIGH_FAN_IN |
| causal_range_candidate384 | domain_and_reference | 129 | 8 | 37 | 6 | KEEP | none |
| causal_range_percentile397 | domain_and_reference | 75 | 7 | 27 | 4 | KEEP | none |
| causal_structure_geometry | domain_and_reference | 334 | 32 | 89 | 79 | IMPROVE | HIGH_BRANCH_SCORE, HIGH_FAN_IN |
| causal_trend_candidate382 | domain_and_reference | 88 | 11 | 19 | 4 | KEEP | none |
| causal_volume_dryup399 | domain_and_reference | 109 | 9 | 27 | 2 | KEEP | none |
| contracts | domain_and_reference | 70 | 5 | 7 | 113 | KEEP | HIGH_FAN_IN |
| cross_zone_validation630 | domain_and_reference | 264 | 10 | 27 | 2 | KEEP | none |
| d1_atr_reconciliation | domain_and_reference | 288 | 27 | 113 | 2 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| d1_mcp_transport_bridge | source_adapter_and_quality | 292 | 11 | 44 | 2 | KEEP | none |
| d1_three_source_observation_audit | domain_and_reference | 336 | 45 | 117 | 0 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| detector_event_validation639 | domain_and_reference | 272 | 20 | 32 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| detector_phase_validation649 | domain_and_reference | 308 | 12 | 25 | 1 | KEEP | none |
| dnse_d1_reference_fallback | source_adapter_and_quality | 368 | 30 | 69 | 5 | IMPROVE | HIGH_BRANCH_SCORE |
| durable_evidence | evidence_and_rights | 184 | 12 | 35 | 3 | IMPROVE | DUPLICATE_AST |
| engine | domain_and_reference | 802 | 145 | 289 | 5 | IMPROVE | FILE_500_PLUS, FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| engineering_contracts | engineering_governance | 175 | 10 | 27 | 5 | KEEP | none |
| engineering_release | engineering_governance | 102 | 19 | 20 | 0 | KEEP | none |
| evidence_checkpoint | evidence_and_rights | 184 | 12 | 36 | 1 | KEEP | none |
| evidence_recovery | evidence_and_rights | 81 | 4 | 23 | 1 | KEEP | none |
| feature_engine460 | domain_and_reference | 50 | 9 | 18 | 31 | KEEP | HIGH_FAN_IN |
| fixture_scan | cache_and_persistence | 88 | 8 | 44 | 0 | KEEP | none |
| hose_session_geometry210 | domain_and_reference | 494 | 28 | 91 | 0 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| incremental_cache | cache_and_persistence | 441 | 23 | 83 | 9 | IMPROVE | HIGH_BRANCH_SCORE |
| legacy_migration | domain_and_reference | 205 | 24 | 98 | 1 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| locked_ui10_binding | domain_and_reference | 413 | 87 | 131 | 3 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| locked_ui10_renderer | domain_and_reference | 352 | 10 | 129 | 1 | IMPROVE | FUNCTION_90_PLUS |
| market_data | domain_and_reference | 162 | 23 | 29 | 130 | IMPROVE | HIGH_BRANCH_SCORE, HIGH_FAN_IN |
| migration_archive | domain_and_reference | 126 | 24 | 69 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| native_minute_bar_source_plan | source_adapter_and_quality | 252 | 15 | 61 | 3 | KEEP | none |
| partition_chunk_cache | cache_and_persistence | 483 | 26 | 49 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| phase_input_routing369 | domain_and_reference | 241 | 16 | 36 | 50 | KEEP | HIGH_FAN_IN |
| position_risk596 | domain_and_reference | 322 | 17 | 31 | 1 | KEEP | none |
| private_cache_signal_ui_preview | domain_and_reference | 164 | 34 | 60 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| private_cache_source_bridge | domain_and_reference | 357 | 27 | 64 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| private_multitf_readiness | domain_and_reference | 308 | 35 | 91 | 90 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE, HIGH_FAN_IN |
| provider_custody_host_plan | evidence_and_rights | 393 | 25 | 47 | 0 | IMPROVE | HIGH_BRANCH_SCORE |
| provider_head_custody | evidence_and_rights | 432 | 40 | 84 | 1 | IMPROVE | HIGH_BRANCH_SCORE |
| provider_review_packet | evidence_and_rights | 264 | 37 | 104 | 0 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| provider_rights_review | evidence_and_rights | 197 | 17 | 58 | 2 | KEEP | none |
| provider_signed_event_chain | evidence_and_rights | 306 | 26 | 81 | 1 | IMPROVE | HIGH_BRANCH_SCORE |
| quality_audit | domain_and_reference | 181 | 14 | 27 | 1 | KEEP | none |
| range_baseline_preview385 | domain_and_reference | 158 | 10 | 17 | 56 | KEEP | HIGH_FAN_IN |
| reference_checkpoint_mac | evidence_and_rights | 168 | 11 | 22 | 0 | KEEP | none |
| reference_checkpoint_signature | evidence_and_rights | 176 | 15 | 35 | 1 | KEEP | none |
| reference_host_dryrun | evidence_and_rights | 154 | 8 | 29 | 0 | KEEP | none |
| reference_journal | evidence_and_rights | 353 | 31 | 56 | 5 | IMPROVE | HIGH_BRANCH_SCORE, DUPLICATE_AST |
| reference_journal_recovery | evidence_and_rights | 298 | 12 | 66 | 3 | KEEP | none |
| reference_offline_verified_archive | evidence_and_rights | 159 | 15 | 96 | 0 | IMPROVE | FUNCTION_90_PLUS |
| reference_pinned_fd | evidence_and_rights | 163 | 23 | 78 | 1 | IMPROVE | HIGH_BRANCH_SCORE, SILENT_EXCEPT |
| reference_storage_preflight | evidence_and_rights | 143 | 22 | 82 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| relative_strength421 | domain_and_reference | 155 | 11 | 14 | 3 | KEEP | none |
| replay | domain_and_reference | 29 | 5 | 7 | 116 | KEEP | HIGH_FAN_IN |
| replay_batch | domain_and_reference | 139 | 13 | 47 | 1 | KEEP | none |
| rvol_tod_contract | domain_and_reference | 357 | 21 | 75 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| s1_choch442 | domain_and_reference | 119 | 11 | 23 | 7 | KEEP | none |
| s1_confirm443 | domain_and_reference | 75 | 9 | 23 | 1 | KEEP | none |
| s1_context_preview439 | domain_and_reference | 199 | 9 | 37 | 59 | KEEP | HIGH_FAN_IN |
| s1_distribution440 | domain_and_reference | 96 | 11 | 21 | 2 | KEEP | none |
| s1_failed_break441 | domain_and_reference | 81 | 11 | 17 | 10 | KEEP | HIGH_FAN_IN |
| s1_holdings445 | domain_and_reference | 64 | 11 | 15 | 10 | KEEP | HIGH_FAN_IN |
| s1_major446 | domain_and_reference | 118 | 10 | 24 | 1 | KEEP | none |
| s1_rf_volume444 | domain_and_reference | 59 | 7 | 18 | 1 | KEEP | none |
| s1_strict447 | domain_and_reference | 54 | 12 | 17 | 1 | KEEP | none |
| s2_context448 | domain_and_reference | 457 | 12 | 30 | 2 | KEEP | none |
| s2_strict453 | domain_and_reference | 71 | 10 | 19 | 1 | KEEP | none |
| s3_context454 | domain_and_reference | 491 | 15 | 31 | 5 | KEEP | none |
| s3_holdings465 | domain_and_reference | 166 | 10 | 18 | 2 | KEEP | none |
| s3_tp458 | domain_and_reference | 153 | 11 | 20 | 2 | KEEP | none |
| s3_tp_event463 | domain_and_reference | 207 | 11 | 23 | 3 | KEEP | none |
| s4_holdings471 | domain_and_reference | 142 | 10 | 18 | 2 | KEEP | none |
| s4_rejection467 | domain_and_reference | 364 | 12 | 19 | 3 | KEEP | none |
| s5_holdings477 | domain_and_reference | 142 | 10 | 18 | 3 | KEEP | none |
| s5_transition473 | domain_and_reference | 445 | 15 | 15 | 6 | KEEP | none |
| s6_breakout479 | domain_and_reference | 431 | 15 | 18 | 6 | IMPROVE | DUPLICATE_AST |
| s6_holdings484 | domain_and_reference | 152 | 14 | 22 | 3 | KEEP | none |
| s6_rf_volume483 | domain_and_reference | 87 | 14 | 17 | 2 | KEEP | none |
| s7_breakdown486 | domain_and_reference | 444 | 15 | 18 | 4 | IMPROVE | DUPLICATE_AST |
| s7_holdings490 | domain_and_reference | 148 | 11 | 19 | 3 | KEEP | none |
| s7_retest_evidence | domain_and_reference | 572 | 21 | 75 | 2 | IMPROVE | FILE_500_PLUS, HIGH_BRANCH_SCORE |
| s8_context492 | domain_and_reference | 390 | 21 | 24 | 3 | IMPROVE | HIGH_BRANCH_SCORE |
| s8_holdings497 | domain_and_reference | 154 | 14 | 22 | 2 | KEEP | none |
| s8_rf_volume496 | domain_and_reference | 87 | 14 | 17 | 2 | KEEP | none |
| segmented_cache | cache_and_persistence | 295 | 27 | 58 | 1 | IMPROVE | HIGH_BRANCH_SCORE |
| session_calendar | domain_and_reference | 128 | 14 | 21 | 3 | KEEP | none |
| source_capability_evidence | domain_and_reference | 231 | 32 | 76 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| source_quality | domain_and_reference | 296 | 39 | 58 | 85 | IMPROVE | HIGH_BRANCH_SCORE, HIGH_FAN_IN |
| ssi_historical_availability | source_adapter_and_quality | 95 | 12 | 45 | 0 | KEEP | none |
| ssi_intraday_label_diagnostics | source_adapter_and_quality | 181 | 17 | 87 | 0 | KEEP | none |
| ssi_intraday_session_probe209 | domain_and_reference | 202 | 38 | 104 | 1 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| ssi_multivenue_review | source_adapter_and_quality | 129 | 11 | 59 | 0 | KEEP | none |
| ssi_source_qualification | source_adapter_and_quality | 345 | 16 | 64 | 2 | KEEP | none |
| ssi_volume_parity | source_adapter_and_quality | 229 | 20 | 63 | 2 | IMPROVE | HIGH_BRANCH_SCORE |
| structural_phase_evidence | domain_and_reference | 611 | 34 | 110 | 6 | IMPROVE | FILE_500_PLUS, FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| synthetic_ablation839 | domain_and_reference | 318 | 15 | 16 | 1 | KEEP | none |
| synthetic_ablation_archive1149 | domain_and_reference | 251 | 9 | 18 | 0 | KEEP | none |
| synthetic_attribution799 | domain_and_reference | 261 | 5 | 14 | 0 | KEEP | none |
| synthetic_benchmark_archive1109 | domain_and_reference | 163 | 7 | 15 | 1 | KEEP | none |
| synthetic_benchmark_bundle1099 | domain_and_reference | 191 | 11 | 17 | 2 | KEEP | none |
| synthetic_benchmark_cost1079 | domain_and_reference | 261 | 7 | 18 | 2 | KEEP | none |
| synthetic_benchmark_detail1119 | domain_and_reference | 313 | 10 | 16 | 0 | KEEP | none |
| synthetic_benchmark_execution1069 | domain_and_reference | 305 | 8 | 17 | 2 | KEEP | none |
| synthetic_benchmark_marks1059 | domain_and_reference | 258 | 11 | 14 | 1 | KEEP | none |
| synthetic_benchmark_regime1089 | domain_and_reference | 250 | 9 | 15 | 1 | KEEP | none |
| synthetic_chain_benchmark1049 | domain_and_reference | 238 | 9 | 17 | 7 | KEEP | none |
| synthetic_chain_regime1039 | domain_and_reference | 184 | 8 | 16 | 1 | KEEP | none |
| synthetic_concurrent759 | domain_and_reference | 240 | 7 | 19 | 2 | KEEP | none |
| synthetic_concurrent_cycle789 | domain_and_reference | 256 | 8 | 16 | 0 | KEEP | none |
| synthetic_concurrent_sell769 | domain_and_reference | 263 | 8 | 25 | 2 | KEEP | none |
| synthetic_constrained_cash929 | domain_and_reference | 208 | 8 | 19 | 5 | KEEP | none |
| synthetic_constrained_mark949 | domain_and_reference | 251 | 10 | 18 | 6 | KEEP | none |
| synthetic_constrained_metrics939 | domain_and_reference | 240 | 5 | 17 | 7 | KEEP | none |
| synthetic_constrained_roundtrip959 | domain_and_reference | 227 | 9 | 17 | 1 | KEEP | none |
| synthetic_cycles749 | domain_and_reference | 263 | 11 | 14 | 3 | KEEP | none |
| synthetic_detector_archive1129 | domain_and_reference | 224 | 8 | 19 | 0 | KEEP | none |
| synthetic_execution659 | domain_and_reference | 427 | 15 | 24 | 19 | KEEP | HIGH_FAN_IN |
| synthetic_experiment709 | domain_and_reference | 304 | 9 | 18 | 8 | KEEP | none |
| synthetic_forward859 | domain_and_reference | 409 | 8 | 15 | 1 | KEEP | none |
| synthetic_gates869 | domain_and_reference | 363 | 7 | 12 | 0 | KEEP | none |
| synthetic_manifest849 | domain_and_reference | 297 | 9 | 14 | 29 | KEEP | HIGH_FAN_IN |
| synthetic_multi_budget969 | domain_and_reference | 205 | 9 | 17 | 3 | KEEP | none |
| synthetic_multi_cash979 | domain_and_reference | 184 | 8 | 20 | 5 | KEEP | none |
| synthetic_multi_cycles1029 | domain_and_reference | 218 | 7 | 12 | 6 | KEEP | none |
| synthetic_multi_mark989 | domain_and_reference | 136 | 9 | 13 | 1 | KEEP | none |
| synthetic_multi_metrics1009 | domain_and_reference | 140 | 3 | 14 | 4 | KEEP | none |
| synthetic_multi_regime1019 | domain_and_reference | 237 | 8 | 15 | 2 | KEEP | none |
| synthetic_multi_roundtrip999 | domain_and_reference | 177 | 9 | 17 | 2 | KEEP | none |
| synthetic_multisell739 | domain_and_reference | 268 | 9 | 21 | 1 | KEEP | none |
| synthetic_multisession729 | domain_and_reference | 257 | 11 | 23 | 3 | KEEP | none |
| synthetic_portfolio669 | domain_and_reference | 332 | 13 | 25 | 24 | KEEP | HIGH_FAN_IN |
| synthetic_portfolio_actions689 | domain_and_reference | 355 | 14 | 23 | 10 | KEEP | HIGH_FAN_IN |
| synthetic_portfolio_metrics699 | domain_and_reference | 324 | 9 | 21 | 11 | KEEP | HIGH_FAN_IN |
| synthetic_portfolio_sales679 | domain_and_reference | 349 | 13 | 27 | 6 | KEEP | none |
| synthetic_roundtrip779 | domain_and_reference | 223 | 7 | 16 | 2 | KEEP | none |
| synthetic_selection819 | domain_and_reference | 279 | 10 | 15 | 1 | KEEP | none |
| synthetic_settled919 | domain_and_reference | 311 | 7 | 17 | 5 | KEEP | none |
| synthetic_shared879 | domain_and_reference | 343 | 10 | 17 | 2 | KEEP | none |
| synthetic_shared_budget899 | domain_and_reference | 288 | 6 | 17 | 8 | KEEP | none |
| synthetic_shared_sale909 | domain_and_reference | 344 | 13 | 19 | 9 | KEEP | none |
| synthetic_shared_sessions889 | domain_and_reference | 275 | 8 | 18 | 8 | KEEP | none |
| synthetic_source_archive1139 | domain_and_reference | 235 | 9 | 18 | 0 | KEEP | none |
| synthetic_temporal809 | domain_and_reference | 330 | 9 | 14 | 2 | KEEP | none |
| synthetic_timeline719 | domain_and_reference | 238 | 8 | 14 | 3 | KEEP | none |
| synthetic_universe829 | domain_and_reference | 310 | 11 | 16 | 5 | KEEP | none |
| unified_mode459 | domain_and_reference | 126 | 14 | 28 | 6 | KEEP | none |
| validation_replay461 | domain_and_reference | 134 | 12 | 19 | 1 | KEEP | none |
| vcbs_source_contract | source_adapter_and_quality | 175 | 19 | 41 | 0 | KEEP | none |
| vn_2026_closure_anchors | domain_and_reference | 102 | 8 | 30 | 0 | KEEP | none |
| vn_backtest_execution_fixture | domain_and_reference | 184 | 18 | 38 | 14 | KEEP | HIGH_FAN_IN |
| vn_release_rollback | engineering_governance | 345 | 35 | 97 | 0 | IMPROVE | FUNCTION_90_PLUS, HIGH_BRANCH_SCORE |
| vwap_contract343 | domain_and_reference | 224 | 33 | 72 | 1 | IMPROVE | HIGH_BRANCH_SCORE |
| zone_manifest_v03 | domain_and_reference | 269 | 18 | 31 | 10 | KEEP | HIGH_FAN_IN |

## Review gates
Any proposed change must freeze current fixture behavior, assess direct
and transitive consumers, test corrupt/stale/source-boundary paths,
and demonstrate a scoped rollback. An unchanged module can be kept.
No market provider rights, live cache, release or OOS are certified.
