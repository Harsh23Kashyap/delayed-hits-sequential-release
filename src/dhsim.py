"""Delayed-hits cache simulator: LRU and LRU-MAD.

Python reimplementation of the request path in cmu-snap/Delayed-Hits at commit
450e6f0d (caching/include/cache_base.hpp, caching/src/cache_lru.cpp,
caching/src/cache_lru_aggdelay.cpp), Clear BSD License, Copyright (c) 2020
Carnegie Mellon University. No source lines were copied.

Semantics kept from the C++ simulator:
- one trace line per timestep; an empty line is an idle timestep;
- insertions are penalised: the first request to an object is a miss;
- a miss at clk t costs Z and its fetch completes at the end of timestep t + Z - 1;
- a request for an object with an outstanding fetch completing at T costs T - t + 1;
- the fetched object enters the cache when its fetch completes; hits cost 0;
- cache size is round(max concurrent objects * cscale / 100), one fully associative set.

Known divergence: when several MAD candidates tie on payoff, the C++ code picks
whichever an unordered_map visits first; here the earliest inserted entry wins.
"""
from collections import OrderedDict, defaultdict
import math


def round_half_up(x):
    return int(math.floor(x + 0.5))


def read_trace(path):
    keys = []
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            keys.append(line.split(";")[1] if line else None)
    return keys


def max_concurrent(keys):
    first, last = {}, {}
    for i, k in enumerate(keys):
        if k is None:
            continue
        first.setdefault(k, i)
        last[k] = i
    points = [(first[k], 0) for k in first] + [(last[k], 1) for k in first]
    points.sort()
    cur = best = 0
    for _, is_end in points:
        cur += -1 if is_end else 1
        best = max(best, cur)
    return best


def cache_entries(keys, cscale):
    return max(1, round_half_up(max_concurrent(keys) * cscale / 100.0))


class LRUPolicy:
    def __init__(self, capacity):
        self.capacity = capacity
        self.q = OrderedDict()

    def record(self, key, clk, z):
        pass

    def contains(self, key):
        return key in self.q

    def on_hit(self, key, clk):
        self.q.move_to_end(key)

    def insert(self, key, clk):
        if len(self.q) == self.capacity:
            self.q.popitem(last=False)
        self.q[key] = None


class MADRecord:
    __slots__ = ("windows", "packets", "last", "start", "cum")

    def __init__(self):
        self.windows = self.packets = self.last = self.start = self.cum = 0

    def record(self, idx, z):
        tssq = idx - self.start
        if self.packets == 0 or tssq >= z:
            self.windows += 1
            self.start = idx
            self.cum += z
        else:
            self.cum += z - tssq
        self.last = idx
        self.packets += 1

    def payoff(self, clk):
        return (self.cum / self.windows) / (clk - self.last + 1)


class LRUMADPolicy:
    def __init__(self, capacity):
        self.capacity = capacity
        self.entries = {}
        self.records = defaultdict(MADRecord)

    def record(self, key, clk, z):
        self.records[key].record(clk, z)

    def contains(self, key):
        return key in self.entries

    def on_hit(self, key, clk):
        pass

    def insert(self, key, clk):
        if len(self.entries) == self.capacity:
            victim, best = None, math.inf
            for cand in self.entries:
                p = self.records[cand].payoff(clk)
                if p < best:
                    victim, best = cand, p
            del self.entries[victim]
        self.entries[key] = None


class StaticPolicy:
    """Cache of size 1 that only ever holds `pinned` (Section 2.4 example)."""

    def __init__(self, pinned):
        self.pinned = pinned
        self.held = False

    def record(self, key, clk, z):
        pass

    def contains(self, key):
        return key == self.pinned and self.held

    def on_hit(self, key, clk):
        pass

    def insert(self, key, clk):
        if key == self.pinned:
            self.held = True


POLICIES = {"lru": LRUPolicy, "lru_mad": LRUMADPolicy}


def simulate(keys, z, policy, release="batch"):
    """Return the per-request latency list (None for idle timesteps).

    release="batch" frees every queued delayed hit when the fetch completes (paper
    and C++ simulator). release="sequential" serves queued requests one per
    timestep after completion, so the k-th queued request waits k extra steps.
    """
    if z < 1:
        raise ValueError("z must be >= 1")
    if release not in ("batch", "sequential"):
        raise ValueError(release)
    seen = set()
    completes_at = {}
    pending = {}
    queue_len = {}
    out = []
    for clk, key in enumerate(keys):
        if key is None:
            out.append(None)
        else:
            policy.record(key, clk, z)
            seen.add(key)
            if policy.contains(key):
                policy.on_hit(key, clk)
                lat = 0
            elif key not in pending:
                target = clk + z - 1
                pending[key] = target
                completes_at[target] = key
                queue_len[key] = 1
                lat = z
            else:
                lat = pending[key] - clk + 1
                if release == "sequential":
                    lat += queue_len[key]
                queue_len[key] += 1
            out.append(lat)
        done = completes_at.pop(clk, None)
        if done is not None:
            del pending[done]
            del queue_len[done]
            policy.insert(done, clk)
    return out


def run(keys, z, policy_name, cscale, release="batch"):
    policy = POLICIES[policy_name](cache_entries(keys, cscale))
    return simulate(keys, z, policy, release)


def per_object_totals(keys, lats):
    tot = defaultdict(int)
    for k, l in zip(keys, lats):
        if k is not None:
            tot[k] += l
    return dict(tot)


def mean_latency(lats):
    vals = [l for l in lats if l is not None]
    return sum(vals) / len(vals)


TOY_PERIOD = ["B", "A", "A", "A", "A", "A", "B", None, None, "B", None, None, "B", None, None, "B", None, None]


def toy_average(policy_kind, z, periods=200, warmup_periods=100):
    """Steady-state mean latency per request for the Section 2.4 sequence.

    Convention fixed before running: repeat the 18-slot period `periods` times,
    discard the first `warmup_periods`, average over the remaining requests.
    """
    keys = TOY_PERIOD * periods
    policy = LRUPolicy(1) if policy_kind == "lru" else StaticPolicy(policy_kind)
    lats = simulate(keys, z, policy)
    start = warmup_periods * len(TOY_PERIOD)
    return mean_latency(lats[start:])
