"""EXP-O1: illustrative energy balance, Vienna Floridsdorf (PROTOCOL_R1 §8). Stated values only plus flagged assumption A1."""
import pandas as pd
from r_lib import RES, fingerprint
Qh, Qc = 3.0, 2.1                       # MW, stated Heizleistung / Kuehlleistung [46]
P = Qh - Qc                              # A1: same operating point, losses neglected
cop = Qh / P
rows = [("heating capacity (delivered, power)", Qh, "MW", "stated [46]"),
        ("cooling capacity (recovered, power)", Qc, "MW", "stated [46]"),
        ("heat-pump electrical input", P, "MW", "derived under A1"),
        ("COP_H at that operating point", cop, "-", "derived under A1; not stated by source"),
        ("recovered share of delivered heat", Qc / Qh, "-", "derived under A1")]
for share in (0.50, 0.70):
    E = 21000 * share
    rows += [(f"annual delivered heat (share {share:.0%})", E, "MWh/yr", "derived from stated 21,000 MWh/yr x stated share"),
             (f"full-load hours at 3.0 MW (share {share:.0%})", E / Qh, "h/yr", "derived"),
             (f"annual recovered heat (share {share:.0%})", E * Qc / Qh, "MWh/yr", "derived under A1 extended to annual mean"),
             (f"annual heat-pump electricity (share {share:.0%})", E / cop, "MWh/yr", "derived under A1 extended to annual mean")]
pd.DataFrame(rows, columns=["quantity", "value", "unit", "basis"]).round(3).to_csv(RES / "expO1_balance.csv", index=False)
fingerprint([RES / "expO1_balance.csv"]); print(pd.read_csv(RES / "expO1_balance.csv").to_string())
