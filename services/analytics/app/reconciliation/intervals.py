from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SerialInterval:
    """An inclusive integer interval within a registry supplied namespace."""

    namespace: str
    start: int
    end: int

    def __post_init__(self) -> None:
        if not self.namespace.strip():
            raise ValueError("A serial namespace is required.")
        if self.start < 0 or self.end < self.start:
            raise ValueError("Serial interval must be nonnegative and ordered.")

    @property
    def quantity(self) -> int:
        return self.end - self.start + 1


def overlap(a: SerialInterval, b: SerialInterval) -> int | None:
    """Return inclusive overlap quantity, or None for incomparable namespaces."""
    if a.namespace != b.namespace:
        return None
    return max(0, min(a.end, b.end) - max(a.start, b.start) + 1)


def merge_intervals(intervals: list[SerialInterval]) -> list[SerialInterval]:
    """Merge overlapping or adjacent intervals only inside the same namespace."""
    result: list[SerialInterval] = []
    for namespace in sorted({i.namespace for i in intervals}):
        ordered = sorted((i for i in intervals if i.namespace == namespace), key=lambda i: (i.start, i.end))
        for item in ordered:
            if result and result[-1].namespace == namespace and item.start <= result[-1].end + 1:
                previous = result[-1]
                result[-1] = SerialInterval(namespace, previous.start, max(previous.end, item.end))
            else:
                result.append(item)
    return result
