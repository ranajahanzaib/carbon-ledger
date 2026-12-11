from hypothesis import given, strategies as st

from app.reconciliation.intervals import SerialInterval, merge_intervals, overlap
from app.reconciliation.parsing import parse_serial_text


@given(st.integers(min_value=0, max_value=10**30), st.integers(min_value=1, max_value=10**12), st.integers(min_value=0, max_value=10**30), st.integers(min_value=1, max_value=10**12))
def test_overlap_is_symmetric(a_start, a_size, b_start, b_size):
    a = SerialInterval("registry:scheme:unit", a_start, a_start + a_size - 1)
    b = SerialInterval("registry:scheme:unit", b_start, b_start + b_size - 1)
    assert overlap(a, b) == overlap(b, a)
    assert 0 <= overlap(a, b) <= min(a.quantity, b.quantity)


def test_namespaces_are_not_compared():
    assert overlap(SerialInterval("vcs:abc", 100, 200), SerialInterval("other:abc", 100, 200)) is None


def test_adjacent_ranges_do_not_overlap_but_merge_as_a_union():
    left, right = SerialInterval("n", 1, 4), SerialInterval("n", 5, 8)
    assert overlap(left, right) == 0
    assert merge_intervals([left, right]) == [SerialInterval("n", 1, 8)]


def test_bad_ranges_are_rejected():
    try:
        SerialInterval("n", 9, 8)
    except ValueError:
        pass
    else:
        raise AssertionError("reversed ranges must fail")


def test_explicit_parser_preserves_original_and_counts_union_once():
    result = parse_serial_text("vcs:project-1:vintage-2020:unit", "0007-10, 10-12\n999999999999999999999999")
    assert result.registry_specific is False
    assert result.intervals[0].original == "0007-10"
    assert result.total_quantity == "7"
    assert result.intervals[-1].start == "999999999999999999999999"


def test_parser_rejects_reversed_and_unsupported_ranges():
    for text in ("10-9", "abc-12", "1/2/3"):
        try:
            parse_serial_text("explicit:namespace", text)
        except ValueError:
            pass
        else:
            raise AssertionError(f"unsupported input should fail: {text}")


@given(st.lists(st.tuples(st.integers(min_value=0, max_value=10**20), st.integers(min_value=0, max_value=1000)), min_size=1, max_size=20))
def test_parsed_union_never_exceeds_sum_of_input_ranges(ranges):
    text = ",".join(f"{start}-{start + width}" for start, width in ranges)
    result = parse_serial_text("registry:project:unit", text)
    submitted_total = sum(width + 1 for _, width in ranges)
    assert 0 < int(result.total_quantity) <= submitted_total
