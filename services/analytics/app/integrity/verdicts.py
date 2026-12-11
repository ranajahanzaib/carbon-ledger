from enum import StrEnum


class Verdict(StrEnum):
    VERIFIED = "VERIFIED AGAINST SNAPSHOT"
    REVIEW = "REVIEW REQUIRED"
    CONFLICT = "CONFLICT DETECTED"
    INSUFFICIENT = "INSUFFICIENT EVIDENCE"


def retirement_verdict(*, source_records_available: bool, conflict_detected: bool = False) -> Verdict:
    if conflict_detected:
        return Verdict.CONFLICT
    if not source_records_available:
        return Verdict.INSUFFICIENT
    return Verdict.REVIEW
