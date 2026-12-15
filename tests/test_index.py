import random

import pytest

from interval import IntervalIndex


def brute_point(intervals, point):
    return sorted(payload for start, end, payload in intervals if start <= point <= end)


def test_point_queries_match_brute_force():
    rng = random.Random(0)
    intervals = []
    index = IntervalIndex()
    for i in range(200):
        start = rng.randint(0, 100)
        end = start + rng.randint(0, 20)
        intervals.append((start, end, i))
        index.add(start, end, i)
    for _ in range(200):
        point = rng.randint(-5, 125)
        assert sorted(index.query_point(point)) == brute_point(intervals, point)


def test_overlap_queries_match_brute_force():
    rng = random.Random(1)
    intervals = []
    index = IntervalIndex()
    for i in range(100):
        start = rng.randint(0, 50)
        end = start + rng.randint(0, 10)
        intervals.append((start, end, i))
        index.add(start, end, i)
    for _ in range(100):
        start = rng.randint(0, 60)
        end = start + rng.randint(0, 8)
        expected = sorted(payload for s, e, payload in intervals if s <= end and e >= start)
        assert sorted(index.query_overlap(start, end)) == expected


def test_nested_intervals_and_touching_edges():
    index = IntervalIndex()
    index.add(0, 10, "outer")
    index.add(2, 3, "inner")
    index.add(10, 12, "touching")
    assert sorted(index.query_point(10)) == ["outer", "touching"]
    assert index.query_point(2.5) == ["inner", "outer"]
    assert index.query_point(11) == ["touching"]


def test_merge_joins_overlapping_and_touching():
    index = IntervalIndex()
    for start, end in [(1, 3), (2, 6), (6, 8), (10, 12), (20, 21)]:
        index.add(start, end)
    assert index.merge() == [(1, 8), (10, 12), (20, 21)]


def test_empty_index():
    index = IntervalIndex()
    assert index.query_point(5) == []
    assert index.query_overlap(0, 10) == []
    assert index.merge() == []


def test_add_after_build_rebuilds_lazily():
    index = IntervalIndex()
    index.add(1, 2, "a")
    assert index.query_point(1.5) == ["a"]
    index.add(3, 4, "b")
    assert index.query_point(3.5) == ["b"]


def test_negative_coordinates():
    index = IntervalIndex()
    index.add(-10, -5, "left")
    index.add(-6, 0, "middle")
    assert sorted(index.query_point(-5)) == ["left", "middle"]
    assert index.query_point(-11) == []


def test_validation():
    with pytest.raises(ValueError):
        IntervalIndex().add(5, 1)
    with pytest.raises(ValueError):
        IntervalIndex().query_overlap(5, 1)
