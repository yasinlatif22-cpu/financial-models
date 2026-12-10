"""Compare V_DCF_Model.xlsx with consensus and market data (snapshot 2026-12-10).

    python analysis/consensus_check.py

Replicates the workbook's DCF in Python (it must reproduce $319.36 or the script stops), then
computes: the WACC and terminal growth the live price and the analyst target imply, the value with
consensus revenue growth, a 3-stage version with a 5-year growth fade, a Monte Carlo over the
uncertain inputs, and a recession-weighted value using Kalshi's 2027 recession odds.
Inputs: the workbook plus data/consensus.json and data/visa_kpis.json (sources named inside).
Writes data/consensus_results.json, which make_figures.py reads for the consensus sheets.
"""
import json
import os

import numpy as np
import openpyxl
from scipy.optimize import brentq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wb = openpyxl.load_workbook(os.path.join(ROOT, "V_DCF_Model.xlsx"), data_only=True)
H, A, W = wb["Historicals"], wb["Assumptions"], wb["WACC"]
con = json.load(open(os.path.join(ROOT, "data", "consensus.json")))

REV0 = H["H8"].value
G = [A[f"{c}8"].value for c in "IJKLM"]
M_EX, LIT, TAX = A["I10"].value, A["I16"].value, A["I14"].value
DA, CAPEX = A["I11"].value, A["I12"].value
RF, ERP, BETA, SPREAD = W["C7"].value, W["C8"].value, W["C9"].value, W["C28"].value
PX, SH, DEBT, CASH = W["C18"].value, H["C37"].value, H["C35"].value, H["C31"].value


def wacc(beta=BETA, erp=ERP, rf=RF):
    ke, kd = rf + beta * erp, (rf + SPREAD) * (1 - TAX)
    e = PX * SH
    return (e * ke + DEBT * kd) / (e + DEBT)


def value(w=None, tg=0.03, g=G, m=M_EX - LIT, fade=0):
    w = wacc() if w is None else w
    path = list(g) + (list(np.linspace(g[-1], tg, fade + 2)[1:-1]) if fade else [])
    r, pv = REV0, 0.0
    for i, gi in enumerate(path):
        r *= 1 + gi
        fcf = r * m * (1 - TAX) + r * DA - r * CAPEX
        pv += fcf / (1 + w) ** (i + 0.5)
    tv = fcf * (1 + tg) / (w - tg)
    return (pv + tv / (1 + w) ** (len(path) - 0.5) - DEBT + CASH) / SH


base = value()
assert abs(base - 319.3648) < 0.01, f"replication failed: {base}"
v = con["V"]
out = {"base": base, "price_valuation_date": PX, "live": v["price"], "targets": v["targets"]}
for lab, p in [("valuation_date", PX), ("live", v["price"]), ("target_mean", v["targets"]["mean"])]:
    out[f"implied_g_{lab}"] = brentq(lambda x: value(tg=x) - p, 0.0, wacc() - 0.001)
    out[f"implied_wacc_{lab}"] = brentq(lambda x: value(w=x) - p, 0.035, 0.15)
cg = [v["rev_est"]["FY2027"] / REV0 - 1, v["rev_est"]["FY2028"] / v["rev_est"]["FY2027"] - 1]
out["consensus_growth"] = cg
out["value_consensus_growth"] = value(g=cg + G[2:])
r27, r28 = REV0 * (1 + G[0]), REV0 * (1 + G[0]) * (1 + G[1])
out["model_rev"] = {"FY2027": r27, "FY2028": r28}
out["model_eps_proxy"] = {"FY2027": r27 * M_EX * (1 - TAX) / SH, "FY2028": r28 * M_EX * (1 - TAX) / SH}
out["beta_values"] = {str(b): value(w=wacc(beta=b)) for b in (0.80, 0.768, 0.721, 0.42)}
out["fade"] = {str(f): value(fade=f) for f in (3, 5, 8)}

rng = np.random.default_rng(7)
n = 20000
beta = rng.normal(0.78, 0.07, n)
erp = rng.uniform(0.0375, 0.05, n)
tg = np.minimum(rng.normal(0.03, 0.004, n), 0.042)
gs, ms = rng.normal(0, 0.01, n), rng.normal(0, 0.015, n)
mc = np.array([value(w=wacc(beta[i], erp[i]), tg=tg[i], g=[x + gs[i] for x in G], m=M_EX - LIT + ms[i], fade=5)
               for i in range(n)])
out["mc"] = {"pct": dict(zip(["p5", "p25", "p50", "p75", "p95"], np.percentile(mc, [5, 25, 50, 75, 95]).tolist())),
             "p_gt_valuation_date": float((mc > PX).mean()), "p_gt_live": float((mc > v["price"]).mean()),
             "p_gt_target_mean": float((mc > v["targets"]["mean"]).mean()),
             "hist": np.histogram(mc, bins=np.arange(220, 520, 10))[0].tolist(), "bins": [220, 520, 10],
             "assumptions": "beta N(0.78,0.07); ERP U(3.75%,5.0%); terminal g N(3.0%,0.4%) capped 4.2%; "
                            "growth shift N(0,1pt); margin shift N(0,1.5pt); 5-year fade; 20,000 draws"}
rec = value(g=[-0.05, 0.12] + G[2:], m=M_EX - LIT - 0.02)   # FY2020-style dip and rebound, margin -2pt
p = con["kalshi"]["recession_2027"]
out["recession"] = {"value": rec, "prob": p, "weighted": (1 - p) * base + p * rec,
                    "scenario": "FY27 revenue -5%, FY28 +12% (FY2020/21 analog), reported margin -2pt"}
k = json.load(open(os.path.join(ROOT, "data", "visa_kpis.json")))
gross = np.array(k["service"]) + np.array(k["data_processing"]) + np.array(k["intl_tx"]) + np.array(k["other"])
inc = np.array(k["client_incentives"])
out["kpis"] = {"fy": k["fy"], "incentives_pct_gross": (inc / gross).tolist(),
               "net_yield_bps": ((gross - inc) / np.array(k["payments_volume_tn"]) / 100).tolist(),   # $mm / $tn -> bps
               "net_check_fy26": float(gross[-1] - inc[-1])}
json.dump(out, open(os.path.join(ROOT, "data", "consensus_results.json"), "w"), indent=1)
print(json.dumps({k2: out[k2] for k2 in ("base", "value_consensus_growth", "fade", "recession")}, indent=1))
print("MC", {k2: round(x, 1) for k2, x in out["mc"]["pct"].items()}, round(out["mc"]["p_gt_live"], 3))
print("implied WACC live", round(out["implied_wacc_live"], 4), "implied g live", round(out["implied_g_live"], 4))
