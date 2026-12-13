"""Unit tests for harness_core.metrics (no ROS required)."""

import math

import pytest
from harness_core.metrics import wilson, wilson_text


def test_empty_denominator_is_not_zero_percent():
    low, high = wilson(0, 0)
    assert math.isnan(low) and math.isnan(high)
    assert wilson_text(0, 0) == "N/A (0 episodes)"


@pytest.mark.parametrize(
    ("k", "n", "expected_low", "expected_high"),
    [
        (9, 10, 0.595844, 0.982124),  # 02 §2 exit-gate note: "roughly 60–98 %"
        (45, 50, 0.786396, 0.956522),  # 02 §7 pitfall: "about 79–96 %"
        (10, 10, 0.722460, 1.000000),  # upper tail must be clipped at 1.0
        (0, 10, 0.000000, 0.277540),  # lower tail must be clipped at 0.0
    ],
)
def test_wilson_matches_reference_values(k, n, expected_low, expected_high):
    low, high = wilson(k, n)
    assert low == pytest.approx(expected_low, abs=1e-5)
    assert high == pytest.approx(expected_high, abs=1e-5)


def test_interval_is_nested_and_ordered():
    for n in (5, 10, 20, 50):
        for k in range(n + 1):
            low, high = wilson(k, n)
            assert math.isclose(low, high) or low <= k / n <= high
            assert 0.0 <= low <= 1.0 and 0.0 <= high <= 1.0


def test_more_evidence_narrows_the_interval():
    width_10 = wilson(9, 10)[1] - wilson(9, 10)[0]
    width_100 = wilson(90, 100)[1] - wilson(90, 100)[0]
    assert width_100 < width_10


@pytest.mark.parametrize(("k", "n"), [(-1, 10), (11, 10), (0, -1)])
def test_impossible_counts_raise(k, n):
    with pytest.raises(ValueError):
        wilson(k, n)


def test_text_carries_count_and_both_bounds():
    text = wilson_text(9, 10)
    assert text.startswith("9/10 (90.0 %) [")
    assert "59.6" in text and "98.2" in text
