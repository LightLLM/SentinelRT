"""Latency analytics — median, p95, p99, max. Never fabricate samples."""
from __future__ import annotations

import statistics
from typing import Sequence

from .protocol import LatencyStats


def percentile(sorted_vals: Sequence[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return float(sorted_vals[f])
    return float(sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f))


def compute_latency_stats(samples_ns: Sequence[int], source: str = "HOST_SIM") -> LatencyStats:
    if not samples_ns:
        return LatencyStats(
            count=0, median_ns=0, p95_ns=0, p99_ns=0, max_ns=0, source=source
        )
    vals = sorted(float(x) for x in samples_ns)
    return LatencyStats(
        count=len(vals),
        median_ns=statistics.median(vals),
        p95_ns=percentile(vals, 95),
        p99_ns=percentile(vals, 99),
        max_ns=vals[-1],
        source=source,
    )
