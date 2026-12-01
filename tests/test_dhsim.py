import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import dhsim  # noqa: E402


def test_miss_then_delayed_hits_then_hit():
    keys = ["a", "a", "a", "a"]
    lats = dhsim.simulate(keys, 3, dhsim.LRUPolicy(1))
    assert lats == [3, 2, 1, 0]


def test_sequential_release_adds_queue_position():
    keys = ["a", "a", "a", "a"]
    lats = dhsim.simulate(keys, 3, dhsim.LRUPolicy(1), release="sequential")
    assert lats == [3, 3, 3, 0]


def test_idle_lines_advance_time():
    keys = ["a", None, None, "a"]
    assert dhsim.simulate(keys, 3, dhsim.LRUPolicy(1)) == [3, None, None, 0]


def test_lru_evicts_least_recent():
    keys = ["a", "b", "a", "c", "b"]
    lats = dhsim.simulate(keys, 1, dhsim.LRUPolicy(2))
    assert lats == [1, 1, 0, 1, 1]


def test_mad_keeps_bursty_object():
    # a is bursty (4 requests in one window); b and c are single requests.
    keys = ["a", "a", "a", "a", "b", "c", None, None, None, None, "a", "a", "a"]
    lru = dhsim.simulate(keys, 4, dhsim.LRUPolicy(2))
    mad = dhsim.simulate(keys, 4, dhsim.LRUMADPolicy(2))
    assert lru[10:] == [4, 3, 2]
    assert mad[10:] == [0, 0, 0]


def test_mad_record_matches_algorithm_1():
    r = dhsim.MADRecord()
    for t in (0, 1, 2, 10):
        r.record(t, 5)
    assert (r.windows, r.cum) == (2, 5 + 4 + 3 + 5)
    assert r.payoff(12) == pytest.approx((17 / 2) / 3)


def test_cache_entries_rounds_half_up():
    keys = [str(i) for i in range(10)]
    assert dhsim.max_concurrent(keys) == 1
    keys = ["a", "b", "a", "b"]
    assert dhsim.max_concurrent(keys) == 2
    assert dhsim.round_half_up(2.5) == 3


def test_z_must_be_positive():
    with pytest.raises(ValueError):
        dhsim.simulate(["a"], 0, dhsim.LRUPolicy(1))
