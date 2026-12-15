"""Point and overlap queries against a brute-force scan."""
import random
import time

from interval import IntervalIndex

rng = random.Random(0)
intervals = []
index = IntervalIndex()
for i in range(100000):
    start = rng.uniform(0, 10000)
    length = rng.expovariate(1 / 50)
    intervals.append((start, start + length, i))
    index.add(start, start + length, i)

t0 = time.perf_counter()
index.build()
build_ms = (time.perf_counter() - t0) * 1000
print(f"{len(intervals)} intervals indexed in {build_ms:.0f} ms, average length "
      f"{sum(e - s for s, e, _ in intervals) / len(intervals):.1f}")

points = [rng.uniform(0, 10000) for _ in range(2000)]
t0 = time.perf_counter()
fast = [len(index.query_point(point)) for point in points]
fast_ms = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
slow = [sum(1 for start, end, _ in intervals if start <= point <= end) for point in points]
slow_ms = (time.perf_counter() - t0) * 1000
print(f"2,000 point queries: indexed {fast_ms:.0f} ms, brute force {slow_ms:.0f} ms "
      f"({slow_ms / fast_ms:.0f}x), identical answers: {fast == slow}")
print(f"average hits per point: {sum(fast) / len(fast):.1f}, max {max(fast)}")

windows = [(rng.uniform(0, 10000), rng.uniform(0, 100)) for _ in range(500)]
t0 = time.perf_counter()
overlap_fast = [len(index.query_overlap(a, a + b)) for a, b in windows]
fast_ms = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
overlap_slow = [sum(1 for s, e, _ in intervals if s <= a + b and e >= a) for a, b in windows]
slow_ms = (time.perf_counter() - t0) * 1000
print(f"500 window queries: indexed {fast_ms:.0f} ms, brute force {slow_ms:.0f} ms "
      f"({slow_ms / fast_ms:.0f}x), identical answers: {overlap_fast == overlap_slow}")

print()
print("merging overlapping bookings into busy blocks")
busy = IntervalIndex()
for name, start, end in [("standup", 9, 11), ("review", 10.5, 12), ("lunch", 12, 13.5),
                         ("interview", 15, 16), ("retro", 16, 18), ("planning", 18.5, 19)]:
    busy.add(start, end, name)
print(f"  merged: {busy.merge()}")
print(f"  booked at 16:30: {busy.query_point(16.5)}")
print(f"  booked from 11:00 to 12:30: {sorted(busy.query_overlap(11, 12.5))}")
