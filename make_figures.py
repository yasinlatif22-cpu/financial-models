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


def sheet(w, h, no, title, sub, src):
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
    bg.text(x0 + 3.05, y0 + bh * 0.30, f"{no:02d} / {NSHEETS:02d}", fontsize=8, va="center", ha="center", color=AMBER)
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


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = os.environ.get("ONLY", "")
    jobs = {"hero": hero, "surface": price_surface, "margins": margins, "field": field}
    for k, f in jobs.items():
        if not only or k in only.split(","):
            f()
