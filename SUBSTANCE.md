# Substance

## What an expert learns
On 2,500 held-out requests from the public example trace, serving queued delayed hits one per timestep instead of all at once widens LRU-MAD's advantage over LRU at Z = 20, but only by 0.0029 (95% CI 0.0007 to 0.0055), so the paper's batch-release simplification barely changes its policy ranking at this scale.

## Strongest objection
The evidence is one 5,000-request example trace with 6 cache entries and Z of 5 to 100 timesteps. That is several orders of magnitude below the paper's traces and latencies, and only 25 of 931 objects drive the difference. The simulator is also a Python reimplementation that has not been checked against the authors' compiled C++ binary. A delta this small could change size or sign on a real CDN or CAIDA trace, at the paper's Z values, or under 64-way set associativity.

## Auditor verdict
Accept, as a small local result. The sealed primary test ran once, a separate validator passed 44 of 44 checks and rejected 6 of 6 planted corruptions, and the clean rerun matched 52 of 52 fields. FINDINGS.md and the site state the effect size plainly (0.0029, about one sixteenth of the 0.046 MDE), the Section 2.4 miss (0 of 12 cells) and the unrun C++ cross-check. The objection above limits how far the result reaches; it does not make the reported numbers wrong. Not parked as thin, because the question is one the paper leaves open in Section 6 and the answer on this slice is stated with its interval and denominator.
