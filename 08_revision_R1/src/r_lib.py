"""R1 revision analyses: shared library (PROTOCOL_R1 §1-2).

Read-only reuse of Phase B `scoring.py`, Phase C `multiscale.py`/`cfg.py` and Phase F2B `f2b_lib.py` / `f2b_01_labels.classify`.
Phase D `d_lib` is NOT imported, because importing it creates folders inside Phase D. The two small helpers needed from it
(`adjust`, `compare`) are re-implemented here verbatim in logic and checked against Phase D outputs by gate G1.
"""
import os, sys, math, json, hashlib
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
HERE = Path(__file__).resolve().parent
AN = HERE.parent                                  # Revision-1/analysis
V2 = AN.parent.parent                             # ECHO_DC_V2
PB, PC, PDR, PF = V2 / "Phase_B_Baseline", V2 / "Phase_C_Multiscale", V2 / "Phase_D_Robustness", V2 / "Phase_F2B_France_Evaluation"
PE = V2 / "Phase_E_External_Validation"
RES = AN / "results"; RES.mkdir(exist_ok=True)
LOGS = AN / "logs"; LOGS.mkdir(exist_ok=True)
sys.path[:0] = [str(PC / "src"), str(PB / "src"), str(PF / "src")]

import numpy as np, pandas as pd
from scipy import stats
import scoring as S          # Phase B (read-only)
import multiscale as M       # Phase C (read-only)
import f2b_lib as FL         # Phase F2B (read-only, pure)

SEED = 20261212
EPS = S.EPS
SCALES = ["1km", "2p5km", "5km", "10km"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fingerprint(paths):
    with open(LOGS / "result_fingerprints.txt", "a") as f:
        for p in paths:
            f.write(f"{pd.Timestamp.utcnow().isoformat()}  {sha(p)}  {Path(p).name}\n")


def n_top(n):
    return int(math.ceil(n * 0.10))


def load_table():
    return M.load_table()


def baseline(df=None, scale="2p5km"):
    df = load_table() if df is None else df
    out, w = M.score_scale(df, scale)
    return out, w


def eq_weights():
    return S.make_equal_weights(S.OPP), S.make_equal_weights(S.FEAS)


def adjust(w, drop=()):
    w2 = {k: v for k, v in w.items() if k not in drop}
    t = sum(w2.values())
    return {k: v / t for k, v in w2.items()}


def score_from_norm(norm, w_opp, w_feas):
    o = S.compute_echo_scores(norm, "x", w_opp, w_feas)
    return pd.DataFrame({"opp": o["opportunity_score_x"].to_numpy(), "feas": o["feasibility_score_x"].to_numpy(),
                         "raw": o["echo_dc_score_raw_x"].to_numpy(), "rank": o["echo_dc_rank_x"].to_numpy()})


def compare(base_rank, alt_rank, k=None):
    b, a = np.asarray(base_rank), np.asarray(alt_rank)
    k = k or n_top(len(b)); ad = np.abs(a - b)
    k20 = int(math.ceil(0.2 * len(b)))
    return {"spearman": float(stats.spearmanr(b, a)[0]), "top_decile_overlap": int(((b <= k) & (a <= k)).sum()),
            "top20pct_overlap": int(((b <= k20) & (a <= k20)).sum()), "top20_overlap": int(((b <= 20) & (a <= 20)).sum()),
            "median_abs_drank": float(np.median(ad)), "max_abs_drank": int(ad.max()),
            "leaving_top_decile": int(((b <= k) & (a > k)).sum())}


# ---------------- French benchmark helpers ----------------
def load_labels():
    lp = PF / "results" / "f2b_labels.csv"
    rec = open(PF / "results" / "f2b_labels.sha256").read().split()[0]
    assert sha(lp) == rec, "label table changed after hashing"
    return pd.read_csv(lp)


def french_frame(extra_vals=None):
    """Return labels joined to inventory index + arms (vals/pos from f2b_lib.load_arms) + raw indicators."""
    lab = load_labels()
    df, vals, pos = FL.load_arms()
    idx = {f: i for i, f in enumerate(df.facility_id)}
    lab["inv"] = lab.facility_id.map(idx).astype(int)
    return lab, df, vals, pos


def strict_position(v):
    return FL.strict_position(v)


def block_boot(groups_lab, stat_fn, reps, seed):
    """Generic paired block bootstrap. groups_lab: block label per row; stat_fn(idx) -> dict of floats (NaN = invalid).
    Returns point, {k: (lo, hi)}, {k: n_valid}, G."""
    n = len(groups_lab)
    allidx = np.arange(n)
    groups = [g.values for _, g in pd.Series(allidx).groupby(np.asarray(groups_lab))]
    point = stat_fn(allidx)
    rng = np.random.default_rng(seed)
    acc = {k: [] for k in point}
    for _ in range(reps):
        idx = FL.draw(groups, rng)
        mv = stat_fn(idx)
        for k in point:
            acc[k].append(mv.get(k, np.nan))
    ci, nv = {}, {}
    for k, v in acc.items():
        v = np.asarray(v, float); ok = np.isfinite(v); nv[k] = int(ok.sum())
        ci[k] = (float(np.quantile(v[ok], 0.05)), float(np.quantile(v[ok], 0.95))) if ok.sum() > 10 else (np.nan, np.nan)
    return point, ci, nv, len(groups)


def auc_safe(y, v):
    y = np.asarray(y).astype(bool)
    if y.all() or (~y).all():
        return np.nan
    return FL.auc(y, v)


def seed_for(*parts):
    return int(np.random.SeedSequence([SEED, *parts]).generate_state(1)[0])


def project_records():
    e = pd.read_csv(PE / "results" / "e3_case_record_ranks_with_groups.csv")
    names = pd.read_csv(PE / "results" / "e3_components_and_roads.csv")[["case_id", "facility"]]
    return e.merge(names, on="case_id", how="left")


def require_gates(*names):
    """Abort unless results/g_gates.json reports the named gates as passed (PROTOCOL_R1 §1)."""
    g = json.load(open(RES / "g_gates.json"))
    bad = [k for k in names if not g.get(k, {}).get("pass")]
    if bad:
        raise SystemExit(f"gate(s) not passed: {bad}")
