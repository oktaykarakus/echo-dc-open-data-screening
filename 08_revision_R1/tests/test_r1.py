"""Unit checks for R1 analysis helpers (run: /usr/bin/python3 -m pytest -q tests)."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np, pandas as pd
from r_lib import FL, auc_safe, compare, adjust


def test_pooled_within_auc_equals_pairwise_definition():
    rng = np.random.default_rng(1); y = rng.integers(0, 2, 200); v = rng.normal(size=200) + y; s = rng.integers(0, 3, 200)
    num = den = 0
    for k in range(3):
        m = s == k; n1, n0 = y[m].sum(), (1 - y[m]).sum(); num += n1 * n0 * FL.auc(y[m].astype(bool), v[m]); den += n1 * n0
    # brute-force: fraction of concordant within-stratum pairs
    c = t = 0
    for k in range(3):
        m = s == k; P, N = v[m][y[m] == 1], v[m][y[m] == 0]
        d = P[:, None] - N[None, :]; c += (d > 0).sum() + 0.5 * (d == 0).sum(); t += d.size
    assert abs(num / den - c / t) < 1e-12


def test_auc_safe_single_class_nan():
    assert np.isnan(auc_safe(np.ones(5), np.arange(5)))


def test_adjust_renormalises():
    w = adjust({"a": .25, "b": .25, "c": .5}, ["c"]); assert w == {"a": .5, "b": .5}


def test_compare_identity():
    r = np.arange(1, 101); m = compare(r, r); assert abs(m["spearman"] - 1) < 1e-12 and m["top_decile_overlap"] == 10 and m["leaving_top_decile"] == 0


def test_mean_preserving_multiplier():
    rng = np.random.default_rng(2); s = 0.3; m = np.exp(rng.normal(0, s, 400000) - s * s / 2); assert abs(m.mean() - 1) < 0.005


def test_logmean_decomposition_closes():
    eps = 1e-6; wo = np.full(3, 1 / 3); wa = np.full(2, .5)
    x, xr = np.array([.2, .9, .4]), np.array([.5, .5, .5]); a, ar = np.array([.1, .8]), np.array([.5, .5])
    O, Or, A, Ar = wo @ x + eps, wo @ xr + eps, wa @ a + eps, wa @ ar + eps
    L = lambda p, q: p if abs(p - q) < 1e-15 else (p - q) / (math.log(p) - math.log(q))   # same guard as exp34.logmean
    terms = list(.5 * wo * (x - xr) / L(O, Or)) + list(.5 * wa * (a - ar) / L(A, Ar))
    assert abs(sum(terms) - (math.log(math.sqrt(O * A)) - math.log(math.sqrt(Or * Ar)))) < 1e-12


def test_qualifying_distance_is_min_over_qualifying_networks():
    import shapely
    nets = shapely.points([0, 1000, 3000], [0, 0, 0]); size = np.array([5, 50, 100]); p = shapely.points([900], [0])
    q = 40; d = shapely.distance(p[0], nets[size >= q]).min()
    assert d == 100  # nearest qualifying (size 50 at x=1000), not nearest network's size


if __name__ == "__main__":   # frozen env has no pytest; minimal runner
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try: f(); print("PASS", k)
            except Exception as e: fails += 1; print("FAIL", k, repr(e))
    sys.exit(fails)
