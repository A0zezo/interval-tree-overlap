# interval-tree-overlap

Point stabbing and overlap queries over intervals, using a sorted array with a prefix maximum of
ends rather than a tree. The walk backwards stops as soon as no earlier interval can reach the query,
so a query costs O(log n + k) for k answers.

## Layout

```
interval/index.py    IntervalIndex with add, build, query_point, query_overlap, merge
tests/test_index.py  8 tests: brute-force agreement, nesting, touching edges, negatives
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
100000 intervals indexed in 57 ms, average length 49.9
2,000 point queries: indexed 1168 ms, brute force 5726 ms (5x), identical answers: True
average hits per point: 497.3, max 571
500 window queries: indexed 378 ms, brute force 1668 ms (4x), identical answers: True

merging overlapping bookings into busy blocks
  merged: [(9, 13.5), (15, 18), (18.5, 19)]
  booked at 16:30: ['retro']
  booked from 11:00 to 12:30: ['lunch', 'review', 'standup']
```

`python -m pytest -q`:

```
8 passed in 0.01s
```

## What the numbers say

- 100,000 random intervals (average length 49.9) index in 57 ms.
- 2,000 point queries take 1,168 ms indexed against 5,726 ms for a full scan, about 5x, and both
  return identical counts. The average query returns 497 intervals, so most of the time is spent
  emitting answers rather than searching: this data is deliberately dense.
- 500 window queries show the same ratio, 378 ms against 1,668 ms, with identical answers.
- Merging overlapping and touching bookings collapses six intervals into three blocks, and the
  payloads make the queries readable: 16:30 is inside "retro", and 11:00 to 12:30 overlaps three
  meetings.

## Limits

- Static: adding an interval marks the index dirty and the next query rebuilds, so incremental
  inserts are O(n log n) each.
- Dense intervals are the bad case for any interval index, and this one is no exception: the prefix
  maximum lets it skip, but 497 answers per query is 497 answers per query.
- No deletion, no interval arithmetic beyond merge, no weighted or open-ended intervals.
- Floats only in practice; integers work but there is no rounding policy.
