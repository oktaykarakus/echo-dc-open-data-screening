"""EXP-5 internal classification and implementation-consistency audit (PROTOCOL_R1 A3 item 6, A4 item 2).

The hand judgements were made by reading each sampled row's OSM tags and name against the FROZEN definitions (A3).
They are encoded below by sample row (verified against uid+name), so the audit is reproducible.
Two parts, reported separately:
 (a) AUTOMATED rule re-implementation check: an independent re-coding of the A3 tag rules (class, indoor status) compared
     with the build output. It is NOT independent of the rules and catches coding errors only; parent absorption,
     100 m merging and already_orig are NOT checked here.
 (b) HAND label per row (A3 rubric: consistent / inconsistent / cannot judge), judged from tags + name against the
     intended meaning of the class; unnamed rows offer nothing beyond the defining tag and are labelled 'cannot judge'.
Results are given per stratum (equal allocation, n=10 per pool stratum) and population-weighted for the primary set.
It is NOT validation of actual public access, pool heating/seasonality, school heat demand or OSM completeness.
Name-based observations (e.g. open-water bathing sites) are descriptive flags only.
"""
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import norm

W = Path(__file__).resolve().parents[1]
v = pd.read_csv(W / "cache/validation_sample_draft.csv", dtype=str).fillna("")
assert len(v) == 130

# (row, expected name prefix) -> flag. Judgements from the hand review on 12 Dec 2026.
OPEN_WATER = {71: "Finnsjön", 72: "Strandbad", 75: "Strømbadet", 78: "Spumbacher", 81: "Site de Ski Nautique",
              94: "Strandbad Rorschach", 98: "Lido del Faro"}       # natural / open-water bathing or non-pool site by name
NAME_ACCESS_TENSION = {2: "Gräfin-Imma-Bad"}                         # named bath, but tagged access=permit (excluded)
CUSTOMERS_ACCESS = None                                              # access=customers counted public by A3 rule (noted)
# Other named rows judged by hand: inconsistent where the name contradicts the class's intended facility type or access
HAND_INCONSISTENT = {**OPEN_WATER, **NAME_ACCESS_TENSION, 34: "Piscine à vagues"}   # 34: wave pool tagged private (absorbed into parent anyway)
HAND_CANNOT = {80: "Beleefpark", 124: "3"}                                         # name too uninformative / adventure park
for D in (OPEN_WATER, NAME_ACCESS_TENSION, HAND_INCONSISTENT, HAND_CANNOT):
    for i, nm in D.items():
        assert v.loc[i, "name"].startswith(nm), (i, v.loc[i, "name"], nm)

PUB, PRIV = {"yes", "public", "customers", "permissive"}, {"private", "no"}
def expected_group(r):
    if r.leisure == "sports_centre" and "swimming" in r.sport.lower(): return "sports_centre_swimming"
    if r.amenity == "public_bath": return "public_bath"
    if r.leisure == "water_park": return "water_park"
    if r.leisure == "swimming_pool":
        a = r.access.strip().lower()
        return "pool_unknown_access" if a == "" else "pool_public" if a in PUB else "pool_private" if a in PRIV else "pool_other_access"
    if r.amenity == "school": return "school"
    return "none"
def expected_indoor(r):
    if "yes" in (r.indoor.lower(), r.covered.lower()) or r.location.lower() == "indoor" or r.building != "": return "indoor"
    if "no" in (r.indoor.lower(), r.covered.lower()) or r.location.lower() == "outdoor": return "outdoor"
    return "unknown"

v["assigned_class"] = np.where(v.sample_set == "school", "school", v.pool_group)
v["expected_class_from_tags"] = v.apply(expected_group, axis=1)
v["class_check"] = np.where(v.assigned_class == v.expected_class_from_tags, "consistent", "inconsistent")
v["in_primary_public_set"] = v.assigned_class.isin(["pool_public", "public_bath", "sports_centre_swimming", "water_park"])
isp = v.sample_set == "pool"
v["indoor_check"] = np.where(isp, np.where(v.indoor_status == v.apply(expected_indoor, axis=1), "consistent", "inconsistent"), "not_applicable")
v["access_value_semantic_note"] = np.where(v.access.str.lower().isin(["unknown", "undefined"]),
                                            "value states unknown access; classed other_access (not public) by A3 rule", "")
v["name_flag"] = ""
v.loc[list(OPEN_WATER), "name_flag"] = "open-water/non-pool bathing site by name (class rule applied as defined)"
v.loc[list(NAME_ACCESS_TENSION), "name_flag"] = "named public-type bath tagged access=permit (excluded by A3 rule)"
v.loc[isp & (v.access.str.lower() == "customers"), "name_flag"] = v.name_flag.where(v.name_flag != "", "access=customers counted public (A3); may be hotel/club pool")
v["hand_label"] = np.where(v["name"].str.strip() == "", "cannot judge", "consistent")
v.loc[list(HAND_CANNOT), "hand_label"] = "cannot judge"
v.loc[list(HAND_INCONSISTENT), "hand_label"] = "inconsistent"
v.to_csv(W / "results/validation_sample.csv", index=False)

def wilson(k, n, z=norm.ppf(0.975)):
    p = k / n; c = (p + z*z/(2*n)) / (1 + z*z/n); h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return max(0, c - h), min(1, c + h)
S = []
def add(part, name, k, n, w=None):
    lo, hi = wilson(k, n) if n else (np.nan, np.nan)
    S.append(dict(part=part, check=name, k=k, n=n, share=k/n if n else np.nan, wilson95_lo=lo, wilson95_hi=hi))
add("a_automated", "class differs from independent re-coding of A3 rules (all rows)", int((v.class_check == "inconsistent").sum()), len(v))
add("a_automated", "indoor_status differs from re-coded symmetric rule (pools; 10/100 before fix)", int((v.indoor_check == "inconsistent").sum()), int(isp.sum()))
for st, sub in v.groupby("stratum"):
    for lab in ("inconsistent", "cannot judge"):
        add("b_hand_by_stratum", f"{st}: {lab}", int((sub.hand_label == lab).sum()), len(sub))
    if st == "pool_public":
        add("b_hand_by_stratum", f"{st}: access=customers (descriptive)", int((sub.access.str.lower() == "customers").sum()), len(sub))
add("b_hand_overall_unweighted", "schools: inconsistent", int(((~isp) & (v.hand_label == "inconsistent")).sum()), int((~isp).sum()))
# population weights for the primary public set (candidate objects per stratum; facilities_summary.csv, ALL)
F = pd.read_csv(W / "results/facilities_summary.csv"); F = F[(F.country == "ALL") & (F.metric == "n")].set_index("category").value
wts = {st: float(F[f"pool_candidate_obj_{st}"]) for st in ("pool_public", "public_bath", "sports_centre_swimming", "water_park")}
def wshare(mask):
    return sum(wts[st] * mask[v.stratum == st].mean() for st in wts) / sum(wts.values())
P = pd.DataFrame(S)
W_ROWS = [dict(part="c_weighted_primary_set", check="hand 'inconsistent' (population-weighted)", share=wshare(v.hand_label == "inconsistent")),
          dict(part="c_weighted_primary_set", check="open-water/non-pool by name (population-weighted)", share=wshare(v.name_flag.str.startswith("open-water"))),
          dict(part="c_weighted_primary_set", check="access=customers (population-weighted)", share=wshare(v.access.str.lower() == "customers")),
          dict(part="c_weighted_primary_set", check="weights (candidate objects): " + ", ".join(f"{k}={int(x)}" for k, x in wts.items()))]
P = pd.concat([P, pd.DataFrame(W_ROWS)], ignore_index=True)
P.to_csv(W / "results/consistency_audit_summary.csv", index=False, float_format="%.4f")
print(P[["part", "check", "k", "n", "share", "wilson95_lo", "wilson95_hi"]].round(3).to_string(index=False))
