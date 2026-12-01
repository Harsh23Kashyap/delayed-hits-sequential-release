# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Source of truth: claims.json.

## C1 (actual local execution)
On the held-out half of the repo's example trace (2,500 requests to 931 objects), serving queued delayed hits one per timestep raised LRU-MAD's relative latency improvement over LRU by 0.0029 at Z = 20 (95% CI 0.0007 to 0.0055).

Evidence: `results/eval/evaluation.json#/results/20/delta`, `results/eval/evaluation.json#/results/20/delta_ci95`, `results/eval/evaluation.json#/results/20/objects`, `PROTOCOL.md`

## C2 (actual local execution)
LRU-MAD improved on LRU by 0.0224 under batch release and by 0.0253 under sequential release.

Evidence: `results/eval/evaluation.json#/results/20/ri_batch`, `results/eval/evaluation.json#/results/20/ri_sequential`

## C3 (actual local execution)
Sequential release added 1,613 timesteps of queueing latency for LRU-MAD and 1,766 for LRU.

Evidence: `results/eval/evaluation.json#/results/20/added_queueing_latency`

## C4 (actual local execution)
25 of 931 objects were discordant, above the floor of 20.

Evidence: `results/eval/evaluation.json#/results/20/discordant_objects_batch`, `PROTOCOL.md`

## C5 (actual local execution)
The effect is about one sixteenth of the planned minimum detectable effect of 0.046, so it is small.

Evidence: `results/eval/evaluation.json#/results/20/delta`, `PROTOCOL.md`

## C6 (actual local execution)
At Z = 5 the result was a tie (delta 0.0018, CI -0.0006 to 0.0040, 26 discordant objects); at Z = 100 it was inconclusive (delta 0.0005, CI -0.0002 to 0.0019), with 17 discordant objects against a floor of 20.

Evidence: `results/eval/evaluation.json#/results/5/delta`, `results/eval/evaluation.json#/results/5/delta_ci95`, `results/eval/evaluation.json#/results/5/discordant_objects_batch`, `results/eval/evaluation.json#/results/100/delta`, `results/eval/evaluation.json#/results/100/delta_ci95`, `results/eval/evaluation.json#/results/100/discordant_objects_batch`

## C7 (separately implemented local validation)
A separate validator passed 44 of 44 checks and rejected 6 of 6 planted corruptions.

Evidence: `results/eval-validation.json#/passed`

## C8 (clean rerun)
A clean rerun from copied sealed files matched 52 of 52 fields exactly.

Evidence: `results/rerun.json#/matched`

## C9 (actual local execution)
On the development slice, LRU-MAD beat LRU at 3 of 3 Z values, with gains of 3% to 5% against the paper's 10% to 35% on its own traces.

Evidence: `results/baseline/baseline.json#/dev`, `BASELINE_FIDELITY.md`

## C10 (actual local execution)
In the Section 2.4 toy example the winning policy matched at 4 of 4 Z values, but 0 of 12 cell values matched the printed table.

Evidence: `results/baseline/baseline.json#/toy_section_2_4`, `BASELINE_FIDELITY.md`

## C11 (unrun)
The check against the authors' compiled C++ simulator has not been run.

Evidence: `PROTOCOL.md`

## C12 (actual local execution, email only)
On 2,500 held-out requests from the artifact's example trace (931 objects, 6 cache entries) at Z = 20, sequential release raised LRU-MAD's relative improvement from 0.0224 to 0.0253, a delta of 0.0029 (95% CI 0.0007 to 0.0055).

Evidence: `results/eval/evaluation.json#/cache_entries`, `#/results/20/objects`, `#/results/20/delta`

## C13 (paper configuration, not run here; email only)
If useful, I would value your view on one question: would 64-way sets or longer fetch latencies be the better next test of this rule?

Evidence: `BASELINE_FIDELITY.md` (the paper's 64-way set association is not used here)
