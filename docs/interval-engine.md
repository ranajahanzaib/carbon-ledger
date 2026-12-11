# Interval engine

The Python `SerialInterval` type uses exact nonnegative integers and inclusive endpoints. `overlap(a,b)` returns `None` for different namespaces and an exact intersection quantity for a matching namespace. `merge_intervals` merges overlapping or adjacent intervals within each namespace without expanding credits into individual rows.

Property-based tests cover symmetry, bounded and nonnegative overlap, namespace isolation, adjacency, reversed ranges, and parser union quantities. The API exposes generic syntax parsing and user-supplied interval comparisons as arithmetic operations, not published evidence. Because the connected source has no transaction-level ranges, the API does not perform retirement joins, conflict grouping, or uncovered-range attribution.
