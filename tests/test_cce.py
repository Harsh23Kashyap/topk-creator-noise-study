import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cce  # noqa: E402


@pytest.mark.parametrize("model", [cce.Gumbel(0.1), cce.Gumbel(0.5), cce.Gaussian(0.1), cce.Gaussian(0.5)])
def test_shares_sum_to_one(model):
    for K in range(1, 6):
        for r in range(K + 1):
            q = K - r
            total = r * model.share(r, q, True) + q * model.share(r, q, False)
            assert total == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("model", [cce.Gumbel(0.5), cce.Gaussian(0.5)])
def test_welfare_equals_total_utility(model):
    _, W, U = cce.profile_table(cce.cluster_sizes(4, 1000, 3), 2, model)
    assert np.allclose(W, U.sum(axis=1))


def test_bound_matches_table_column():
    assert round(cce.bound(0.1, 2), 2) == 1.93
    assert round(cce.bound(0.5, 5), 2) == 1.52
    assert cce.bound(0.5, 1) == pytest.approx(2.0)


def test_gaussian_k1_matches_gumbel_k1():
    g, n = cce.Gumbel(0.3), cce.Gaussian(0.3)
    assert n.pi(1, 0) == pytest.approx(g.pi(1, 0))
    assert n.pi(0, 1) == pytest.approx(g.pi(0, 1), abs=1e-9)


def test_gaussian_single_noise_mean_zero():
    model = cce.Gaussian(0.5)
    assert model.pi(0, 1) == pytest.approx(0.0, abs=1e-9)
    assert model.pi(1, 1) > 1.0


def test_two_clusters_k1_is_four_thirds():
    ratio, _, _ = cce.poa(cce.cluster_sizes(2, 1000, 0), 1, cce.Gumbel(0.1))
    assert ratio == pytest.approx(4.0 / 3.0, abs=1e-6)


def test_cluster_sizes_sum():
    s = cce.cluster_sizes(5, 1000, 7)
    assert s.sum() == 1000 and s[0] == 500 and (s > 0).all()
