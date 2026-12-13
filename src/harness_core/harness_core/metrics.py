"""Rate statistics shared by the evaluator and the dashboard.

Pure Python: no rclpy, no ROS messages, no pandas. The benchmark reports every rate
as a count, a percentage and a Wilson 95 % interval (03 §7, 04 §11); a small sample
must never be summarised by a bare percentage, so the helpers here always carry the
denominator with the interval.
"""

from __future__ import annotations

from math import nan, sqrt

Z_95 = 1.96


def wilson(k: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """Wilson score interval for ``k`` successes in ``n`` trials.

    Returns ``(low, high)`` clipped to ``[0, 1]``. When ``n == 0`` the interval is
    ``(nan, nan)`` rather than ``(0, 0)``: an empty denominator is "not measured",
    not "zero percent".
    """
    if n < 0 or k < 0 or k > n:
        raise ValueError(f"invalid counts: k={k}, n={n}")
    if n == 0:
        return (nan, nan)
    p = k / n
    d = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / d
    half = z * sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def wilson_text(k: int, n: int, z: float = Z_95) -> str:
    """``"k/n (pp.p %) [lo–hi %]"`` — the display format required by 04 §11.

    ``N/A`` when ``n == 0``, so a missing denominator is visible in the dashboard
    instead of hidden inside a zero.
    """
    if n == 0:
        return "N/A (0 episodes)"
    low, high = wilson(k, n, z)
    return f"{k}/{n} ({100.0 * k / n:.1f} %) [{100.0 * low:.1f}–{100.0 * high:.1f} %]"
