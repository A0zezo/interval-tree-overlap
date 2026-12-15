"""Interval stabbing and overlap queries over a sorted array with a prefix maximum.

Intervals are kept sorted by start, with the running maximum of ends alongside. A point query
binary-searches for the last start at or before the point, then walks backwards only while the
prefix maximum still reaches the point, so the walk stops as soon as no earlier interval can
overlap. That is O(log n + k) for k answers, and it needs no tree nodes.
"""
from __future__ import annotations

import bisect


class IntervalIndex:
    def __init__(self):
        self._intervals: list[tuple[float, float, object]] = []
        self._starts: list[float] = []
        self._prefix_max_end: list[float] = []
        self._dirty = False

    # ---------- building ----------
    def add(self, start: float, end: float, payload=None):
        if end < start:
            raise ValueError("end must not be before start")
        self._intervals.append((start, end, payload))
        self._dirty = True
        return self

    def build(self):
        self._intervals.sort(key=lambda item: (item[0], item[1]))
        self._starts = [start for start, _, _ in self._intervals]
        running = float("-inf")
        maxima = []
        for _, end, _ in self._intervals:
            running = max(running, end)
            maxima.append(running)
        self._prefix_max_end = maxima
        self._dirty = False
        return self

    def _ensure_built(self):
        if self._dirty:
            self.build()

    def __len__(self):
        return len(self._intervals)

    # ---------- queries ----------
    def query_point(self, point: float):
        """Intervals containing the point (inclusive on both ends)."""
        self._ensure_built()
        index = bisect.bisect_right(self._starts, point) - 1
        hits = []
        while index >= 0 and self._prefix_max_end[index] >= point:
            start, end, payload = self._intervals[index]
            if start <= point <= end:
                hits.append(payload)
            index -= 1
        return hits

    def query_overlap(self, start: float, end: float):
        """Intervals that intersect [start, end]."""
        if end < start:
            raise ValueError("end must not be before start")
        self._ensure_built()
        index = bisect.bisect_right(self._starts, end) - 1
        hits = []
        while index >= 0 and self._prefix_max_end[index] >= start:
            istart, iend, payload = self._intervals[index]
            if istart <= end and iend >= start:
                hits.append(payload)
            index -= 1
        return hits

    def merge(self):
        """Merge overlapping or touching intervals, returning (start, end) pairs."""
        self._ensure_built()
        merged = []
        for start, end, _ in self._intervals:
            if merged and start <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], end))
            else:
                merged.append((start, end))
        return merged
