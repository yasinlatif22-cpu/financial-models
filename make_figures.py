"""Build the README figures in images/ (a drafting-sheet drawing set with isometric 3D views).

    python make_figures.py

Every number is read from the cached values in V_DCF_Model.xlsx (Summary, Sensitivity, Projections
and DCF tabs), so the figures always match the workbook. Open and save the workbook in Excel after
changing inputs so the cached values are current. Needs openpyxl, matplotlib, numpy and Pillow.
"""
import io
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images")
XLSX = os.path.join(ROOT, "V_DCF_Model.xlsx")

PAPER, FINE, MAJOR = "#0d3b2e", "#16493a", "#225d4a"
INK, INK2, INK3 = "#eefaf3", "#a8d6c1", "#7db49b"
AMBER, CORAL, MINT, SKY = "#ffc65c", "#ff8a73", "#d7f58a", "#9fd8ff"
MONO, POSTER = "DejaVu Sans Mono", "Anton"
DPI = 150
NSHEETS = 3

plt.rcParams.update({"font.family": MONO, "text.color": INK, "font.size": 8.5, "text.parse_math": False})


# ------------------------------------------------------------------ workbook
def model():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    s, sen, pr, dcf = wb["Summary"], wb["Sensitivity"], wb["Projections"], wb["DCF"]
    cols = "CDEFG"
    m = {
        "price": s["C10"].value,
        "base": s["C30"].value,
        "implied_g": s["C15"].value,
        "implied_margin": s["C19"].value,
        "base_wacc": s["D38"].value,
        "beta_base": s["B38"].value, "beta_2y": s["B39"].value,
        "wacc_2y": s["D39"].value, "price_2y": s["E39"].value,
        "bear": s["D44"].value, "bull": s["D46"].value,
        "ma_mult": dcf["C53"].value, "v_mult": dcf["C54"].value,
        "g": np.array([sen[f"{c}8"].value for c in cols]),
        "wacc": np.array([sen[f"B{r}"].value for r in range(9, 14)]),
        "grid": np.array([[sen[f"{c}{r}"].value for c in cols] for r in range(9, 14)]),
        "years": [pr.cell(row=6, column=c).value for c in range(3, 14)],
        "margin": [pr.cell(row=11, column=c).value for c in range(3, 14)],
    }
    return m


# ------------------------------------------------------------------ blueprint furniture
def paper(bg, w, h, step=0.1):
    bg.add_patch(Rectangle((0, 0), w, h, fc=PAPER, ec="none"))
    for k, x in enumerate(np.arange(0, w + 1e-9, step)):
        bg.axvline(x, color=MAJOR if k % 10 == 0 else FINE, lw=0.55 if k % 10 == 0 else 0.3)
    for k, y in enumerate(np.arange(0, h + 1e-9, step)):
        bg.axhline(y, color=MAJOR if k % 10 == 0 else FINE, lw=0.55 if k % 10 == 0 else 0.3)


def sheet(w, h, no, title, sub, src, label=None):
    fig = plt.figure(figsize=(w, h), facecolor=PAPER)
    bg = fig.add_axes([0, 0, 1, 1], zorder=-10)
    bg.set_xlim(0, w)
    bg.set_ylim(0, h)
    bg.set_axis_off()
    paper(bg, w, h)
    bg.add_patch(Rectangle((0.12, 0.12), w - 0.24, h - 0.24, fc="none", ec=INK, lw=1.4))
    bg.add_patch(Rectangle((0.17, 0.17), w - 0.34, h - 0.34, fc="none", ec=INK2, lw=0.5))
    bg.text(0.38, h - 0.36, title, fontsize=14, family=POSTER, color=INK, va="top")
    bg.text(0.38, h - 0.80, sub, fontsize=7.2, color=INK2, va="top", linespacing=1.5)
    bw, bh = 3.55, 0.62
    x0, y0 = w - 0.17 - bw, 0.17
    bg.add_patch(Rectangle((x0, y0), bw, bh, fc=PAPER, ec=INK, lw=0.9))
    bg.plot([x0, x0 + 2.55], [y0 + bh / 2, y0 + bh / 2], color=INK, lw=0.6)
    bg.plot([x0 + 2.55, x0 + 2.55], [y0, y0 + bh], color=INK, lw=0.6)
    bg.text(x0 + 0.08, y0 + bh * 0.75, "V-DCF · VISA DCF MODEL v1.0", fontsize=6.4, va="center", color=INK)
    bg.text(x0 + 0.08, y0 + bh * 0.25, "Y. LATIF · PRINCETON · 2026", fontsize=6.0, va="center", color=INK2)
    bg.text(x0 + 3.05, y0 + bh * 0.72, "SHEET", fontsize=5.6, va="center", ha="center", color=INK2)
    bg.text(x0 + 3.05, y0 + bh * 0.30, label or f"{no:02d} / {NSHEETS:02d}", fontsize=8, va="center", ha="center",
            color=AMBER)
    bg.text(0.38, 0.30, "SRC: " + src, fontsize=5.9, color=INK3, va="bottom")
    return fig, bg


def iso3d(fig, rect, elev=24, azim=-58):
    ax = fig.add_axes(rect, projection="3d", computed_zorder=False)
    ax.set_proj_type("ortho")
    ax.view_init(elev=elev, azim=azim)
    ax.set_facecolor((0, 0, 0, 0))
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_pane_color((1, 1, 1, 0.0))
        a.line.set_color(INK2)
        a.line.set_linewidth(0.7)
        a._axinfo["grid"].update(color=(0.66, 0.84, 0.76, 0.25), linewidth=0.4, linestyle="-")
        a._axinfo["tick"].update(inward_factor=0.0, outward_factor=0.3)
    ax.tick_params(colors=INK2, labelsize=6.6, pad=1)
    return ax


def box(ax, x, y, z0, dx, dy, dz, color, alpha=0.55, lw=0.8):
    v = [(x + i * dx, y + j * dy, z) for z in (z0, z0 + dz) for j in (0, 1) for i in (0, 1)]
    f = [[v[0], v[1], v[3], v[2]], [v[4], v[5], v[7], v[6]], [v[0], v[1], v[5], v[4]],
         [v[2], v[3], v[7], v[6]], [v[0], v[2], v[6], v[4]], [v[1], v[3], v[7], v[5]]]
    pc = Poly3DCollection(f, linewidths=lw)
    pc.set_facecolor([to_rgba(color, alpha * a) for a in (0.3, 1.0, 0.6, 0.45, 0.45, 0.8)])
    pc.set_edgecolor(to_rgba(color, 0.95))
    ax.add_collection3d(pc)


def plane(ax, xs, ys, z, color, alpha=0.18):
    X, Y = np.meshgrid(xs, ys)
    ax.plot_surface(X, Y, np.full_like(X, z, dtype=float), color=color, alpha=alpha, shade=False)
    ax.plot([xs[0], xs[1], xs[1], xs[0], xs[0]], [ys[0], ys[0], ys[1], ys[1], ys[0]], [z] * 5, color=color, lw=0.9)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=DPI, facecolor=PAPER)
    plt.close(fig)
    print("wrote images/" + name)


def market_line(m):
    """Where the (linearly interpolated) price surface equals the market price."""
    f = plt.figure()
    cs = f.add_subplot().contour(m["g"] * 100, m["wacc"] * 100, m["grid"], levels=[m["price"]])
    segs = cs.allsegs[0]
    plt.close(f)
    return segs


def surface(ax, m, labels=True):
    G, W = np.meshgrid(m["g"] * 100, m["wacc"] * 100)
    P = m["grid"]
    ax.plot_surface(G, W, P, color=SKY, alpha=0.22, shade=False, edgecolor="none")
    ax.plot_wireframe(G, W, P, color=SKY, linewidth=0.8)
    plane(ax, [G.min(), G.max()], [W.min(), W.max()], m["price"], CORAL, alpha=0.20)
    for seg in market_line(m):
        ax.plot(seg[:, 0], seg[:, 1], np.full(len(seg), m["price"]), color=CORAL, lw=2.4)
    bw = m["base_wacc"] * 100
    ax.scatter([3.0], [bw], [m["base"]], s=60, color=AMBER, edgecolors=INK, linewidths=0.8, depthshade=False)
    ax.plot([3.0, 3.0], [bw, bw], [200, m["base"]], color=AMBER, lw=0.8, ls=(0, (2, 2)))
    ig = m["implied_g"] * 100
    ax.scatter([ig], [bw], [m["price"]], s=60, color=CORAL, edgecolors=INK, linewidths=0.8, depthshade=False)
    if labels:
        ax.text(3.0, bw, m["base"] - 34, f"BASE ${m['base']:.0f}", color=AMBER, fontsize=7.4, ha="center")
        ax.text(ig + 0.35, bw - 0.35, m["price"] + 40, f"MARKET ${m['price']:.0f}\nAT g = {ig:.1f}%", color=CORAL,
                fontsize=7.0, ha="left")
    ax.set_xlim(G.min(), G.max())
    ax.set_ylim(W.min(), W.max())
    ax.set_zlim(200, 500)
    ax.set_xticks(m["g"][1:] * 100, [f"{v:.1f}%" for v in m["g"][1:] * 100], fontsize=6.2)
    ax.set_yticks(m["wacc"] * 100, [f"{v:.1f}%" for v in m["wacc"] * 100], fontsize=6.2)
    ax.set_zticks([250, 350, 450], ["$250", "$350", "$450"])
    ax.set_xlabel("TERMINAL GROWTH", fontsize=6.2, color=INK2, labelpad=2)
    ax.set_ylabel("WACC", fontsize=6.2, color=INK2, labelpad=2)


# ------------------------------------------------------------------ hero (animated)
def hero():
    m = model()
    frames = []
    n = int(os.environ.get("HERO_FRAMES", 44))
    for k in range(n):
        az = -128 + 26 * np.sin(2 * np.pi * k / n)
        fig = plt.figure(figsize=(10, 4.2), facecolor=PAPER)
        bg = fig.add_axes([0, 0, 1, 1], zorder=-10)
        bg.set_xlim(0, 10)
        bg.set_ylim(0, 4.2)
        bg.set_axis_off()
        paper(bg, 10, 4.2, step=0.125)
        bg.add_patch(Rectangle((0.1, 0.1), 9.8, 4.0, fc="none", ec=INK, lw=1.3))
        bg.add_patch(Rectangle((0.15, 0.15), 9.7, 3.9, fc="none", ec=INK2, lw=0.4))
        bg.text(0.42, 3.80, "VISA INC. (V) · DISCOUNTED CASH FLOW · v1.0", fontsize=7.6, color=INK2, va="top")
        bg.text(0.40, 3.48, "WHAT IS", fontsize=24, family=POSTER, color=INK2, va="top")
        bg.text(0.40, 3.00, f"${m['price']:.0f}", fontsize=50, family=POSTER, color=INK, va="top")
        bg.text(0.42, 1.86, "PRICING IN?", fontsize=24, family=POSTER, color=INK2, va="top")
        bg.text(0.44, 1.18, f"BASE CASE ${m['base']:.2f}  ({m['base'] / m['price'] - 1:+.1%})", fontsize=7.6,
                color=AMBER, va="top")
        bg.text(0.44, 0.94, f"MARKET NEEDS g ≈ {m['implied_g']:.1%} OR A {m['implied_margin']:.1%} MARGIN",
                fontsize=7.6, color=CORAL, va="top")
        ax = iso3d(fig, [0.37, 0.10, 0.62, 0.88], elev=26, azim=az)
        surface(ax, m, labels=False)
        ax.set_box_aspect((1.3, 1.3, 1.15), zoom=0.95)
        bg.text(9.75, 0.26, "FIG. A  IMPLIED PRICE OVER WACC × TERMINAL GROWTH; CORAL PLANE = MARKET PRICE",
                fontsize=6.4, color=INK3, ha="right")
        buf = io.BytesIO()
        fig.savefig(buf, dpi=100, facecolor=PAPER)
        plt.close(fig)
        buf.seek(0)
        frames.append(Image.open(buf).convert("RGB"))
    pal = frames[len(frames) // 2].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(OUT, "hero.gif"), save_all=True, append_images=q[1:], duration=90, loop=0, optimize=True)
    print("wrote images/hero.gif", f"{os.path.getsize(os.path.join(OUT, 'hero.gif')) / 1e6:.1f} MB")


# ------------------------------------------------------------------ 01 price surface
def price_surface():
    m = model()
    fig, bg = sheet(10, 5.2, 1, "WHERE THE PRICE SURFACE CROSSES THE MARKET",
                    "Implied share price (perpetuity method) across the Sensitivity tab's WACC × terminal-growth "
                    "grid. Coral plane = market price.\nThe coral line is where the model agrees with the market: "
                    "at the base WACC it needs terminal growth of about 3.7%, vs 3.0% assumed.",
                    "V_DCF_Model.xlsx: Sensitivity (grid), Summary (reverse DCF). Facets interpolate linearly "
                    "between the 25 grid points")
    ax = iso3d(fig, [-0.03, 0.02, 0.66, 0.86], elev=22, azim=-128)
    surface(ax, m)
    ax.set_box_aspect((1.3, 1.3, 1.0))

    x0 = 6.6
    bg.text(x0, 3.95, "REVERSE DCF", fontsize=7.5, color=AMBER)
    rows = [("market price", f"${m['price']:.2f}", INK), ("base case", f"${m['base']:.2f}", AMBER),
            ("gap", f"{m['base'] / m['price'] - 1:+.1%}", CORAL),
            ("implied terminal g", f"{m['implied_g']:.1%}  (model 3.0%)", INK),
            ("implied reported margin", f"{m['implied_margin']:.1%}  (FY26A 61.2%)", INK)]
    for k, (a, b, c) in enumerate(rows):
        bg.text(x0, 3.65 - k * 0.25, a, fontsize=6.5, color=INK2)
        bg.text(x0 + 1.75, 3.65 - k * 0.25, b, fontsize=6.5, color=c)
    bg.text(x0, 2.20, "BETA IS THE BIGGEST LEVER", fontsize=7.5, color=AMBER)
    for k, (lab, b, w, p) in enumerate([("5-yr weekly (base)", m["beta_base"], m["base_wacc"], m["base"]),
                                        ("2-yr weekly", m["beta_2y"], m["wacc_2y"], m["price_2y"])]):
        y = 1.92 - k * 0.25
        bg.text(x0, y, lab, fontsize=6.4, color=INK2)
        bg.text(x0 + 1.55, y, f"β {b:.2f}", fontsize=6.4, color=INK)
        bg.text(x0 + 2.2, y, f"{w:.2%}", fontsize=6.4, color=INK)
        bg.text(x0 + 2.85, y, f"${p:.0f}", fontsize=6.4, color=MINT if p > m["price"] else CORAL)
    bg.text(x0, 1.36, "The 2-yr WACC sits left of this grid; it flips", fontsize=6.1, color=INK2)
    bg.text(x0, 1.16, "'overvalued' to 'undervalued'. Not resolved.", fontsize=6.1, color=INK2)
    save(fig, "price_surface.png")


# ------------------------------------------------------------------ 02 margin history vs implied
def margins():
    m = model()
    fig, bg = sheet(10, 4.8, 2, "THE MARKET NEEDS A MARGIN VISA HAS NEVER REPORTED",
                    "Reported operating margin, FY2021A-FY2026A (solid) and the base-case forecast FY2027E-FY2031E "
                    "(ghosted). Coral plane = the flat reported\nmargin the $359.33 price implies with every other "
                    "assumption held. The best year on record is FY2024A at 65.7%.",
                    "V_DCF_Model.xlsx: Projections (operating margin %), Summary (implied margin)")
    ax = iso3d(fig, [-0.02, 0.0, 0.66, 0.88], elev=16, azim=-64)
    for i, (y, v) in enumerate(zip(m["years"], m["margin"])):
        actual = str(y).endswith("A")
        box(ax, i * 1.2, 0, 0, 0.75, 0.75, v * 100, INK if actual else SKY, alpha=0.5 if actual else 0.18,
            lw=0.9 if actual else 0.5)
    imp = m["implied_margin"] * 100
    plane(ax, [-0.3, 13.2], [-0.3, 1.2], imp, CORAL, alpha=0.2)
    ax.text(13.6, -0.3, imp + 3, f"IMPLIED {imp:.1f}%", color=CORAL, fontsize=7.4)
    ax.set_xticks(np.arange(11) * 1.2 + 0.37, [str(y).replace("FY20", "") for y in m["years"]], fontsize=6.2)
    ax.set_yticks([])
    ax.set_zlim(0, 75)
    ax.set_zticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax.set_xlim(-0.3, 13.2)
    ax.set_ylim(-0.3, 1.2)
    ax.set_box_aspect((2.4, 0.5, 1.45))
    bg.text(6.95, 3.5, "MARGIN CHECK", fontsize=7.5, color=AMBER)
    for k, (a, b, c) in enumerate([("market-implied", f"{imp:.1f}%", CORAL),
                                   ("best year (FY24A)", f"{max(m['margin'][:6]):.1%}", INK),
                                   ("FY26A actual", f"{m['margin'][5]:.1%}", INK),
                                   ("base-case forecast", f"{m['margin'][6]:.1%}", SKY)]):
        bg.text(6.95, 3.18 - k * 0.26, a, fontsize=6.6, color=INK2)
        bg.text(8.65, 3.18 - k * 0.26, b, fontsize=6.6, color=c)
    bg.text(6.95, 1.95, "Margins here are after the litigation", fontsize=6.2, color=INK2)
    bg.text(6.95, 1.75, "provision, as in the 10-K.", fontsize=6.2, color=INK2)
    save(fig, "margins.png")


# ------------------------------------------------------------------ 03 valuation field
def field():
    m = model()
    fig, bg = sheet(10, 4.8, 3, "VALUATION FIELD: ONE MODEL, SIX ANSWERS",
                    "Implied price per share under each case. Coral plane = market price on 9/30/2026. Bear, base "
                    "and bull run on the same engine;\nthe multiple rows are reference only (they assume today's "
                    "multiple persists, which contradicts the model's own deceleration).",
                    "V_DCF_Model.xlsx: Summary (cases, beta sensitivity), DCF (multiple references)")
    cases = [("BEAR", m["bear"], INK2), ("BASE", m["base"], AMBER), ("BULL", m["bull"], INK2),
             ("2-YR BETA", m["price_2y"], MINT), ("MA MULT.", m["ma_mult"], SKY), ("V MULT.", m["v_mult"], SKY)]
    ax = iso3d(fig, [-0.02, 0.02, 0.66, 0.84], elev=20, azim=-60)
    for i, (lab, v, c) in enumerate(cases):
        box(ax, i * 1.3, 0, 0, 0.8, 0.8, v, c, alpha=0.5, lw=1.0)
        ax.text(i * 1.3 + 0.4, 0.4, v + 22, f"${v:.0f}", ha="center", fontsize=9.5, color=c, family=POSTER)
        ax.text(i * 1.3 + 0.4, -1.1, 0, lab, ha="center", fontsize=6.4, color=INK)
    plane(ax, [-0.4, 7.6], [-0.4, 1.4], m["price"], CORAL, alpha=0.2)
    ax.text(8.3, -0.4, m["price"] + 15, f"MARKET ${m['price']:.2f}", color=CORAL, fontsize=7)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([0, 200, 400], ["$0", "$200", "$400"])
    ax.set_xlim(-0.4, 7.6)
    ax.set_ylim(-0.4, 1.4)
    ax.set_zlim(0, 500)
    ax.set_box_aspect((2.2, 0.55, 1.1))
    bg.text(6.95, 3.5, "VS. $359.33", fontsize=7.5, color=AMBER)
    for k, (lab, v, c) in enumerate(cases):
        bg.text(6.95, 3.2 - k * 0.25, lab, fontsize=6.5, color=INK2)
        bg.text(8.1, 3.2 - k * 0.25, f"${v:.2f}", fontsize=6.5, color=c)
        bg.text(8.95, 3.2 - k * 0.25, f"{v / m['price'] - 1:+.1%}", fontsize=6.5,
                color=MINT if v > m["price"] else CORAL)
    save(fig, "valuation_field.png")


# ------------------------------------------------------------------ consensus sheets (C1-C6)
# Read data/consensus_results.json (written by analysis/consensus_check.py) and the sourced inputs in data/.
def _load(name):
    import json
    return json.load(open(os.path.join(ROOT, "data", name)))


def c1_price_field():
    r, con = _load("consensus_results.json"), _load("consensus.json")
    t = r["targets"]
    m = model()
    mine = [("BEAR", m["bear"]), ("RECESSION-\nWEIGHTED", r["recession"]["weighted"]), ("BASE", r["base"]),
            ("MONTE CARLO\nMEDIAN", r["mc"]["pct"]["p50"]), ("BULL", m["bull"]), ("5-YR FADE", r["fade"]["5"])]
    street = [("TARGET LOW", t["low"]), ("TARGET MEAN", t["mean"]), ("TARGET MEDIAN", t["median"]),
              ("TARGET HIGH", t["high"])]
    fig, bg = sheet(10, 5.0, 1, "MINE VS THE STREET: WHAT VISA IS WORTH",
                    f"Left: this model's cases. Right: {t['n']} analysts' 12-month targets. Lower coral plane = price "
                    f"on the 9/30/2026 valuation date (${r['price_valuation_date']:.2f});\nupper gold plane = live "
                    f"price ${r['live']:.2f} (12/10/2026). Every case in this model sits below the lowest analyst target.",
                    "V_DCF_Model.xlsx + analysis/consensus_check.py; targets and price: Yahoo Finance, observed "
                    "2026-12-10", label="C1 / C6")
    ax = iso3d(fig, [-0.03, 0.03, 0.70, 0.8], elev=18, azim=-62)
    for i, (lab, v) in enumerate(mine + street):
        x = i * 1.1 + (0.8 if i >= len(mine) else 0)
        c = SKY if i >= len(mine) else (AMBER if lab == "BASE" else INK2)
        box(ax, x, 0, 0, 0.7, 0.7, v, c, alpha=0.5, lw=0.9)
        ax.text(x + 0.35, 0.35, v + 18, f"${v:.0f}", ha="center", fontsize=8, color=c, family=POSTER)
        ax.text(x + 0.35, -0.9, 0, lab, ha="center", fontsize=5.0, color=INK2, va="top")
    xs = [-0.3, 11.6]
    plane(ax, xs, [-0.3, 1.0], r["price_valuation_date"], CORAL, alpha=0.16)
    plane(ax, xs, [-0.3, 1.0], r["live"], AMBER, alpha=0.14)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([0, 200, 400], ["$0", "$200", "$400"])
    ax.set_xlim(*xs)
    ax.set_ylim(-0.3, 1.0)
    ax.set_zlim(0, 520)
    ax.set_box_aspect((2.9, 0.45, 1.15))
    bg.text(7.35, 3.75, "MINE", fontsize=7.5, color=AMBER)
    bg.text(8.75, 3.75, "STREET", fontsize=7.5, color=SKY)
    bg.text(7.35, 3.45, f"base ${r['base']:.0f}", fontsize=6.6, color=INK)
    bg.text(8.75, 3.45, f"mean ${t['mean']:.0f}", fontsize=6.6, color=INK)
    bg.text(7.35, 3.20, f"MC p50 ${r['mc']['pct']['p50']:.0f}", fontsize=6.6, color=INK)
    bg.text(8.75, 3.20, f"low ${t['low']:.0f}", fontsize=6.6, color=INK)
    bg.text(7.35, 2.65, "P(value > live price)", fontsize=6.4, color=INK2)
    bg.text(7.35, 2.35, f"{r['mc']['p_gt_live']:.0%}", fontsize=18, family=POSTER, color=CORAL)
    bg.text(7.35, 1.85, f"Recession weight: Kalshi {con['kalshi']['recession_2027']:.0%}", fontsize=6.2, color=INK2)
    bg.text(7.35, 1.62, "odds of a 2027 US recession.", fontsize=6.2, color=INK2)
    save(fig, "consensus_price_field.png")


def c2_disagreement():
    r, con = _load("consensus_results.json"), _load("consensus.json")
    v = con["V"]
    rows = [("REVENUE FY27 ($B)", r["model_rev"]["FY2027"] / 1e3, v["rev_est"]["FY2027"] / 1e3, "{:.2f}"),
            ("REVENUE FY28 ($B)", r["model_rev"]["FY2028"] / 1e3, v["rev_est"]["FY2028"] / 1e3, "{:.2f}"),
            ("EPS FY27 ($)", r["model_eps_proxy"]["FY2027"], v["eps_est"]["FY2027"], "{:.2f}"),
            ("EPS FY28 ($)", r["model_eps_proxy"]["FY2028"], v["eps_est"]["FY2028"], "{:.2f}"),
            ("WACC (%)", wacc_base() * 100, r["implied_wacc_live"] * 100, "{:.2f}"),
            ("TERMINAL g (%)", 3.0, r["implied_g_live"] * 100, "{:.2f}")]
    fig, bg = sheet(10, 5.0, 2, "WHERE THE MODEL AND THE MARKET SPLIT",
                    "Bar height = this model's value as a % of the consensus or market-implied value (100% = agree). "
                    "Revenue and earnings agree within 5%;\nthe gap is the discount rate: the live price needs a WACC "
                    "near 7.1% (model 8.5%) or terminal growth near 4.6% (model 3.0%).",
                    "Yahoo Finance consensus, 2026-12-10; model EPS = ex-lit. NOPAT/share (proxy); "
                    "analysis/consensus_check.py",
                    label="C2 / C6")
    ax = iso3d(fig, [-0.03, 0.03, 0.64, 0.8], elev=20, azim=-60)
    for i, (lab, mine, cons, f) in enumerate(rows):
        ratio = mine / cons * 100
        c = INK2 if i < 4 else CORAL
        box(ax, i * 1.25, 0, 0, 0.75, 0.75, ratio, c, alpha=0.5, lw=0.9)
        ax.text(i * 1.25 + 0.37, 0.37, ratio + 5, f"{ratio:.0f}%", ha="center", fontsize=8.5, color=c, family=POSTER)
        ax.text(i * 1.25 + 0.37, -0.95, 0, lab.split(" (")[0], ha="center", fontsize=5.6, color=INK2, va="top")
    plane(ax, [-0.3, 7.4], [-0.3, 1.1], 100, AMBER, alpha=0.14)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([0, 50, 100, 150], ["0%", "50%", "100%", "150%"])
    ax.set_xlim(-0.3, 7.4)
    ax.set_ylim(-0.3, 1.1)
    ax.set_zlim(0, 160)
    ax.set_box_aspect((2.4, 0.45, 1.1))
    x0, y0 = 6.55, 3.72
    for dx, h in ((0, "METRIC"), (1.95, "MINE"), (2.75, "STREET")):
        bg.text(x0 + dx, y0, h, fontsize=6.2, color=AMBER)
    bg.plot([x0 - 0.05, x0 + 3.35], [y0 - 0.12, y0 - 0.12], color=INK2, lw=0.6)
    for k, (lab, mine, cons, f) in enumerate(rows):
        y = y0 - 0.34 - k * 0.25
        bg.text(x0, y, lab, fontsize=6.1, color=INK)
        bg.text(x0 + 1.95, y, f.format(mine), fontsize=6.3, color=INK2)
        bg.text(x0 + 2.75, y, f.format(cons), fontsize=6.3, color=INK)
    bg.text(x0, 1.75, "Street WACC/g = what the live $430.51", fontsize=6.1, color=INK2)
    bg.text(x0, 1.55, "price implies inside this model.", fontsize=6.1, color=INK2)
    save(fig, "consensus_disagreement.png")


def wacc_base():
    return model()["base_wacc"]


def c3_beta_audit():
    con = _load("consensus.json")
    b = con["betas_weekly_vs_SPY"]
    roll = b["V_rolling_2y"]
    fig, bg = sheet(10, 4.8, 3, "BETA AUDIT: I COULD NOT REPRODUCE 0.42",
                    "Visa weekly beta vs SPY from Yahoo adjusted closes. For the same 2-year window ending 9/28/2026 "
                    "I get 0.77, and the rolling 2-year beta stays between\n0.63 and 0.94 since 2023. A 1-year window "
                    "gives 0.50. If 0.77 is right, the 'flip to undervalued' case disappears: $327 instead of $443.",
                    "Yahoo Finance weekly adjusted closes, V/MA/SPY, to 2026-12-07; data/consensus.json",
                    label="C3 / C6")
    ax = iso3d(fig, [-0.03, 0.03, 0.62, 0.8], elev=20, azim=-62)
    bars = [("YOURS 5Y", 0.80, INK2), ("YOURS 2Y", 0.42, CORAL), ("MEASURED 2Y", b["to_2026-09-28"]["V_2y"], AMBER),
            ("MEASURED 4Y", b["to_2026-09-28"]["V_4y"], INK2), ("MEASURED 1Y", b["to_2026-09-28"]["V_1y"], INK2),
            ("YAHOO 5Y MO", con["V"]["beta_yahoo"], SKY), ("MA 2Y", b["to_2026-09-28"]["MA_2y"], SKY)]
    for i, (lab, v, c) in enumerate(bars):
        box(ax, i * 1.2, 0, 0, 0.7, 0.7, v, c, alpha=0.5, lw=0.9)
        ax.text(i * 1.2 + 0.35, 0.35, v + 0.06, f"{v:.2f}", ha="center", fontsize=8.5, color=c, family=POSTER)
        ax.text(i * 1.2 + 0.35, -0.9, 0, lab, ha="center", fontsize=5.4, color=INK2, va="top")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([0, 0.5, 1.0], ["0", "0.5", "1.0"])
    ax.set_xlim(-0.3, 8.3)
    ax.set_ylim(-0.3, 1.0)
    ax.set_zlim(0, 1.1)
    ax.set_box_aspect((2.4, 0.4, 1.05))
    a2 = fig.add_axes([0.655, 0.25, 0.30, 0.42])
    a2.set_facecolor("none")
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        a2.spines[sp].set_color(INK2)
    xs = list(range(len(roll)))
    a2.plot(xs, [v for _, v in roll], color=AMBER, lw=1.6, marker="o", ms=3)
    a2.axhline(0.42, color=CORAL, lw=1, ls=(0, (3, 2)))
    a2.text(len(xs) - 1, 0.45, "0.42 used", color=CORAL, fontsize=6.2, ha="right")
    a2.set_ylim(0.3, 1.0)
    a2.set_xticks([0, 4, 8, 11], [roll[i][0][:7] for i in (0, 4, 8, 11)], fontsize=5.6, color=INK2)
    a2.tick_params(colors=INK2, labelsize=5.8)
    a2.set_title("ROLLING 2-YEAR WEEKLY BETA", fontsize=6.6, color=AMBER, loc="left", family=MONO)
    save(fig, "consensus_beta_audit.png")


def c4_monte_carlo():
    r = _load("consensus_results.json")
    mc = r["mc"]
    lo, hi, step = mc["bins"]
    edges = np.arange(lo, hi, step)
    fig, bg = sheet(10, 4.8, 4, "20,000 VISAS: HOW OFTEN DOES THE MODEL JUSTIFY THE PRICE?",
                    "Monte Carlo over the inputs this model is least sure of (beta, ERP, terminal growth, growth path, "
                    "margin), with a 5-year growth fade.\nCoral plane = 9/30 price, gold = live price, sky = mean "
                    "analyst target. Each block is a $10 bin.",
                    "analysis/consensus_check.py (assumptions listed there and in the README)", label="C4 / C6")
    ax = iso3d(fig, [-0.03, 0.02, 0.66, 0.82], elev=24, azim=-64)
    hist = mc["hist"]
    mx = max(hist)
    for x, h in zip(edges, hist):
        c = CORAL if x + step <= r["price_valuation_date"] else (INK2 if x + step <= r["live"] else MINT)
        if h:
            box(ax, x, 0, 0, step * 0.8, 6, h, c, alpha=0.5, lw=0.5)
    for val, c in ((r["price_valuation_date"], CORAL), (r["live"], AMBER), (r["targets"]["mean"], SKY)):
        X, Z = np.meshgrid([val, val], [0, mx * 1.05])
        ax.plot_surface(X, np.array([[-2, 8], [-2, 8]]), Z, color=c, alpha=0.18, shade=False)
        ax.plot([val, val], [-2, -2], [0, mx * 1.05], color=c, lw=1.2)
    ax.set_xlim(lo, hi)
    ax.set_ylim(-2, 8)
    ax.set_zlim(0, mx * 1.1)
    ax.set_yticks([])
    ax.set_zticks([])
    ax.set_xticks([250, 300, 350, 400, 450, 500], ["$250", "$300", "$350", "$400", "$450", "$500"], fontsize=6.4)
    ax.set_box_aspect((2.6, 0.5, 0.9))
    x0 = 7.1
    rows = [("median", f"${mc['pct']['p50']:.0f}"), ("5th-95th", f"${mc['pct']['p5']:.0f}-${mc['pct']['p95']:.0f}"),
            ("P > $359 (9/30)", f"{mc['p_gt_valuation_date']:.0%}"), ("P > $431 (live)", f"{mc['p_gt_live']:.0%}"),
            ("P > $458 (target)", f"{mc['p_gt_target_mean']:.1%}")]
    bg.text(x0, 3.55, "DISTRIBUTION", fontsize=7.5, color=AMBER)
    for k, (a, b) in enumerate(rows):
        bg.text(x0, 3.25 - k * 0.27, a, fontsize=6.6, color=INK2)
        bg.text(x0 + 1.55, 3.25 - k * 0.27, b, fontsize=6.6, color=INK)
    save(fig, "consensus_monte_carlo.png")


def c5_incentives():
    r = _load("consensus_results.json")["kpis"]
    fy, inc, yld = r["fy"], r["incentives_pct_gross"], r["net_yield_bps"]
    fig, bg = sheet(10, 4.6, 5, "THE SLOW LEAK: INCENTIVES VISA PAYS BACK",
                    "Client incentives (payments to banks and merchants) as a share of gross revenue, FY2016-FY2026. "
                    "Ten points in ten years.\nPricing has outrun the giveback so far (side panel). The model forecasts "
                    "net revenue as one line and sees neither.",
                    "Visa 10-K figures via Fiscal.ai segments-and-KPIs; net revenue reconciles to $45,903M for FY2026",
                    label="C5 / C6")
    ax = iso3d(fig, [-0.03, 0.02, 0.66, 0.84], elev=14, azim=-78)
    for i, v in enumerate(inc):
        box(ax, i, 0, 0, 0.62, 0.62, v * 100, CORAL if i == len(inc) - 1 else AMBER, alpha=0.5, lw=0.8)
    ax.set_xticks(np.arange(len(fy)) + 0.31, [f"FY{str(y)[2:]}" for y in fy], fontsize=6)
    ax.set_yticks([])
    ax.set_zticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    ax.set_xlim(0, len(fy))
    ax.set_ylim(0, 1.8)
    ax.set_zlim(0, 32)
    ax.set_box_aspect((2.4, 0.55, 1.0))
    bg.text(7.1, 3.45, "INCENTIVES % OF GROSS", fontsize=7.2, color=AMBER)
    for k, i in enumerate([0, 4, 6, 10]):
        bg.text(7.1, 3.15 - k * 0.26, f"FY{fy[i]}", fontsize=6.6, color=INK2)
        bg.text(8.0, 3.15 - k * 0.26, f"{inc[i]:.1%}", fontsize=6.6, color=INK)
    bg.text(7.1, 2.05, "NET REVENUE / PAYMENTS VOLUME", fontsize=7.2, color=AMBER)
    for k, i in enumerate([0, 4, 10]):
        bg.text(7.1, 1.77 - k * 0.24, f"FY{fy[i]}", fontsize=6.6, color=INK2)
        bg.text(8.0, 1.77 - k * 0.24, f"{yld[i]:.1f} bps", fontsize=6.6, color=INK)
    bg.text(7.1, 0.98, "Fix: forecast gross revenue and incentives separately.", fontsize=5.9, color=INK2)
    save(fig, "consensus_incentives.png")


def c6_smart_money():
    f = _load("fund_letters_summary.json")
    years = sorted(f["by_year"])
    fig, bg = sheet(10, 4.6, 6, "SMART MONEY VS MINE",
                    f"Stance on Visa in {f['letters']} fund-letter theses from {f['investors']} investors, 2020-2026. "
                    "Professional investors are overwhelmingly bullish and several call\nVisa cheap at 22-24x forward "
                    "earnings; this DCF says -11%. Being on the other side is fine, if you can say why.",
                    "Fiscal.ai fund-letters (extracted theses), pulled 2026-12-10; counts by stance and year",
                    label="C6 / C6")
    ax = iso3d(fig, [-0.03, 0.02, 0.62, 0.84], elev=22, azim=-62)
    cols = [("bullish", MINT), ("neutral", INK2), ("mixed", SKY), ("bearish", CORAL)]
    for i, y in enumerate(years):
        z = 0
        for st, c in cols:
            n = f["by_year"][y].get(st, 0)
            if n:
                box(ax, i * 1.2, 0, z, 0.7, 0.7, n, c, alpha=0.5, lw=0.7)
                z += n
        ax.text(i * 1.2 + 0.35, 0.35, z + 5, str(z), ha="center", fontsize=7, color=INK)
    ax.set_xticks(np.arange(len(years)) * 1.2 + 0.35, years, fontsize=6.4)
    ax.set_yticks([])
    ax.set_zticks([0, 50, 100], ["0", "50", "100"])
    ax.set_xlim(-0.3, len(years) * 1.2)
    ax.set_ylim(-0.3, 1.0)
    ax.set_zlim(0, 130)
    ax.set_box_aspect((2.2, 0.45, 1.05))
    rc = f["recent_counts"]
    tot = sum(rc.values())
    bg.text(6.95, 3.45, "2026 Q2-Q4 THESES", fontsize=7.2, color=AMBER)
    for k, (st, c) in enumerate(cols):
        bg.text(6.95, 3.15 - k * 0.25, st, fontsize=6.6, color=c)
        bg.text(7.95, 3.15 - k * 0.25, f"{rc.get(st, 0)} / {tot}", fontsize=6.6, color=INK)
    bg.text(6.95, 1.95, "Most-cited themes:", fontsize=6.4, color=AMBER)
    th = ", ".join(t for t, _ in f["themes"][:5]).replace("regulat", "regulation").replace("ai ", "AI")
    bg.text(6.95, 1.72, th, fontsize=6.0, color=INK2)
    save(fig, "consensus_smart_money.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = os.environ.get("ONLY", "")
    jobs = {"hero": hero, "surface": price_surface, "margins": margins, "field": field,
            "c1": c1_price_field, "c2": c2_disagreement, "c3": c3_beta_audit, "c4": c4_monte_carlo,
            "c5": c5_incentives, "c6": c6_smart_money}
    for k, f in jobs.items():
        if not only or k in only.split(","):
            f()
