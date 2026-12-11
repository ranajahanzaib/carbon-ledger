from __future__ import annotations

import re

from pydantic import BaseModel, Field

from app.reconciliation.intervals import SerialInterval, merge_intervals

_RANGE = re.compile(r"^(?P<start>[0-9]+)(?:\s*(?:-|\.\.)\s*(?P<end>[0-9]+))?$")


class ParsedInterval(BaseModel):
    namespace: str
    start: str
    end: str
    quantity: str
    original: str


class SerialParseRequest(BaseModel):
    # A user-supplied, fully qualified namespace is mandatory. This parser does
    # not claim that any registry-specific grammar has been validated.
    namespace: str = Field(min_length=1, max_length=200)
    serial_text: str = Field(min_length=1, max_length=20_000)


class SerialParseResult(BaseModel):
    parser: str = "explicit-namespace-integer-v1"
    registry_specific: bool = False
    source_coverage_available: bool = False
    intervals: list[ParsedInterval]
    total_quantity: str


def parse_serial_text(namespace: str, text: str) -> SerialParseResult:
    namespace = namespace.strip()
    if not namespace:
        raise ValueError("Provide the complete serial namespace; registry formats are not inferred.")
    tokens = [token.strip() for token in re.split(r"[,;\n\r]+", text) if token.strip()]
    if not tokens:
        raise ValueError("Enter at least one integer serial or inclusive range.")
    if len(tokens) > 1000:
        raise ValueError("A maximum of 1,000 intervals can be parsed per request.")
    parsed: list[ParsedInterval] = []
    for token in tokens:
        match = _RANGE.fullmatch(token)
        if not match:
            raise ValueError(f"Unsupported serial syntax: {token!r}. Use integer or start-end ranges, separated by commas or lines.")
        start_text = match.group("start")
        end_text = match.group("end") or start_text
        start, end = int(start_text), int(end_text)
        try:
            interval = SerialInterval(namespace, start, end)
        except ValueError as exc:
            raise ValueError(f"Invalid interval {token!r}: {exc}") from exc
        parsed.append(ParsedInterval(namespace=namespace, start=str(start), end=str(end), quantity=str(interval.quantity), original=token))
    union = merge_intervals([SerialInterval(item.namespace, int(item.start), int(item.end)) for item in parsed])
    total = sum(item.quantity for item in union)
    return SerialParseResult(intervals=parsed, total_quantity=str(total))
