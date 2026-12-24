"""Denk. (7) testleri: yogunluk esigi ile cekirdek kosulu esdegerdir.

Calistirma: python -m pytest tests -q
"""

import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.dbscan_from_scratch import (  # noqa: E402
    ball_volume,
    density_estimate,
    density_threshold,
)


def test_ball_volume_known_values():
    assert math.isclose(ball_volume(1), 2.0)
    assert math.isclose(ball_volume(2), math.pi)
    assert math.isclose(ball_volume(3), 4.0 / 3.0 * math.pi)


def test_density_threshold_equivalent_to_core_condition():
    # f_hat(x) >= lambda  <=>  |N_eps(x)| >= MinPts  (Denk. (3) ve (7))
    rng = np.random.default_rng(0)
    n, d, eps, min_pts = 500, 2, 0.3, 4
    counts = rng.integers(1, 30, size=n)
    lhs = density_estimate(counts, n, d, eps) >= density_threshold(
        n, d, eps, min_pts
    )
    assert np.array_equal(lhs, counts >= min_pts)
