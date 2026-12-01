# Ideas

Quick depth, 2026-12-01.

## Candidates
1. Sequential release of queued delayed hits. Serve the k-th queued request k timesteps after the fetch completes, instead of all at once, and measure how LRU-MAD's relative gain over LRU changes. Addresses the first simulator assumption named in Section 6. Cost: one flag in the simulator.
2. Mean-preserving jitter in fetch latency. Draw each fetch time from a distribution with mean Z and ask whether MAD's fixed-Z AggDelay estimate still ranks objects well. Addresses the deterministic-latency assumption. Needs a seeded random source per fetch.
3. Randomised eviction among the lowest-payoff candidates, as a first probe of the authors' expectation that randomised algorithms can beat the Omega(kZ) bound. Needs several seeds per Z and a worst-case input, so it is the most expensive of the three.

## Novelty check
Not searched (quick depth). Closest paper already met in the reading: the source paper itself, which names sequential release, variable latency and randomised algorithms as open questions in Section 6 and evaluates none of them. No claim of novelty is made beyond that.

## Chosen hypothesis
Candidate 1. Mechanism: under sequential release each extra request queued behind a miss adds one more timestep, so the cost of missing an object grows with the number of requests in its miss window. MAD's rank already weights objects by that window delay and keeps them cached more often than LRU, so MAD should absorb less of the added queueing latency than LRU.

Prediction at Z = 20 on the held-out half of the example trace: delta = RI(sequential) minus RI(batch) is above zero, where RI = 1 minus total latency of LRU-MAD divided by total latency of LRU.

Outcomes that can be told apart:
- delta CI above zero: supports.
- delta CI below zero: refutes (sequential release erodes MAD's advantage).
- delta CI inside plus or minus 0.04: tie.
- CI half-width above 0.04, or fewer than 20 discordant objects: inconclusive.
Mechanism check: the added latency (sequential minus batch) summed over requests must be smaller for LRU-MAD than for LRU. If delta is positive but this check fails, the result is not attributed to the mechanism.
