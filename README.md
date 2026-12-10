<p align="center">
  <img src="images/hero.gif" width="100%" alt="Animated drafting-sheet banner: what is $359 pricing in? Base case $319.36 (-11.1%); the market needs terminal growth of about 3.7% or a 69.0% margin, beside a rotating 3D surface of implied price over WACC and terminal growth cut by a plane at the market price.">
</p>

# Financial Models

Valuation models built in Excel.

| Model | Base case | Reverse DCF | Biggest lever |
|---|---|---|---|
| **Visa (V) DCF v1.0**, valued 9/30/2026 | **$319.36** vs $359.33 market (-11.1%) | Price needs g ≈ **3.7%** (model 3.0%) or a **69.0%** reported margin (FY26A 61.2%) | Beta window: 2-yr beta gives **$443.43** (+23.4%) |

## Visa Inc. (V): Discounted Cash Flow

### What does Visa's price already assume?

**Finding: at $359.33, the market is pricing in more than this model's base case supports, but the conclusion flips if you use a shorter beta window.**

- **Reverse DCF.** Holding this model's assumptions fixed except one at a time, the current price needs either a terminal growth rate of **~3.7%** (the model assumes 3.0%) or a sustained flat *reported* operating margin of **~69.0%** (FY2026A actual: 61.2%). That margin is above every reported margin in the six years of history here (the highest was 65.7%, in FY2024).
- **Base case.** A perpetuity-growth DCF (g = 3.0%, WACC = 8.49%) gives **$319.36 per share against the $359.33 reference price, or -11.1%**.
- **Beta sensitivity.** The base case uses a 5-year weekly beta of 0.80. A 2-year weekly beta of 0.42, computed the same way from the same source, cuts WACC to 6.96% and gives **$443.43 (+23.4% vs. $359.33)**. The shorter window turns "overvalued" into "undervalued," so beta is the single input most of the conclusion rides on. I have not resolved which window is right, or why beta fell this much; both are open questions on the Summary tab.

| Beta window | Beta | WACC | Implied price | vs. $359.33 |
|---|---|---|---|---|
| 5-year weekly (base case) | 0.80 | 8.49% | **$319.36** | -11.1% |
| 2-year weekly | 0.42 | 6.96% | **$443.43** | +23.4% |

![Sheet 01: 3D surface of implied share price over the WACC by terminal-growth sensitivity grid, cut by a coral plane at the $359.33 market price; the coral intersection line marks where the model matches the market, at about 3.7% terminal growth for the base WACC.](images/price_surface.png)

![Sheet 02: 3D bars of Visa's reported operating margin, FY2021A to FY2026A, and the base-case forecast to FY2031E, all below a coral plane at the 69.0% margin the market price implies.](images/margins.png)

![Screenshot of the Summary tab of V_DCF_Model.xlsx showing the reverse DCF question, implied terminal growth and margin, the $319.36 base case, and the beta sensitivity table.](images/summary-tab.png)

*The Summary tab of `V_DCF_Model.xlsx`, rendered from the v1.0 file: the reverse DCF, the base-case price and the beta sensitivity.*

### Download the model

**[Download `V_DCF_Model.xlsx` (v1.0)](https://github.com/yasinlatif22-cpu/financial-models/raw/main/V_DCF_Model.xlsx)** | [Changelog](CHANGELOG.md)

**Status: complete (v1.0).** Every item in the old "Known issues" list has been addressed, the rebuild went through a review pass that caught and fixed real bugs (see `CHANGELOG.md`), and the headline numbers were recomputed outside Excel from the workbook's own inputs. Open limitations are listed under "Known issues (still open)".

Both reverse-DCF levers alone would need to move further than the historical record or this model's own terminal-growth assumption supports. That gap, not a single point estimate, is the finding.

### Model outputs

Valuation date 9/30/2026 -- the single date behind every input (price, Treasury yield, ERP, cash, debt, shares). The old version mixed 6/30, 9/30 and 10/2/2026.

| Method | Implied share price | vs. market ($359.33) |
|---|---|---|
| **Perpetuity growth (g = 3.0%, WACC = 8.49%) -- base case** | **$319.36** | **-11.1%** |
| Exit multiple at 15.4x (set equal to the perpetuity-implied multiple, so identical by construction, not an independent check) | $319.36 | -11.1% |
| *Reference only -- if today's actual multiple persisted to FY2031E unchanged:* | | |
| &nbsp;&nbsp;Mastercard's current EV/EBITDA (22.1x) | $429.88 | +19.6% |
| &nbsp;&nbsp;Visa's own current EV/EBITDA (23.1x) | $446.47 | +24.2% |
| &nbsp;&nbsp;Old model's exit multiple (18.0x, never sourced) | $362.32 | +0.8% |

The reference rows are a deliberate point, not a hedge: Visa and Mastercard both currently trade well above the multiple this DCF's own growth and margin assumptions can justify by FY2031E. Carrying today's multiple forward unchanged would contradict the model's own premise that growth decelerates -- so the cross-check doesn't do that (see `CHANGELOG.md` for the old, unsourced 18.0x this replaced).

### Bull / base / bear

![Sheet 03: 3D columns of implied price for bear $292, base $319, bull $349, 2-year beta $443, and the Mastercard and Visa multiple references $430 and $446, against a coral plane at the $359.33 market price.](images/valuation_field.png)

Same engine as the base case (see "How it is built"), scaled from it -- not a shortcut formula.

| Case | Implied price |
|---|---|
| Bear (growth and margin both -150bp vs. base, every forecast year) | $292.09 |
| **Base (actual glide path)** | **$319.36** |
| Bull (growth and margin both +150bp vs. base, every forecast year) | $348.71 |

### How it is built

Seven tabs: Summary, Assumptions, Historicals, Projections, DCF, WACC, Sensitivity.

- Historicals FY2021A-FY2026A (FY2026 is now an actual year: the 10-K was filed 2026-11-05), projections FY2027E-FY2031E.
- The DCF discounts FY2027E-FY2031E free cash flow using the mid-year convention.
- Revenue growth glide path: 11.0%, 10.5%, 9.5%, 8.75%, 8.0%.
- Operating margin: flat 65.1% ex-litigation (re-based to the FY2026A actual; the old version assumed 66.5%), *minus* a flat 3.6% litigation-provision assumption, for an effective *reported* margin of ~61.5% in the FCF build -- confirmed by re-deriving it from the formulas, not assumed: litigation is and was always deducted in the actual DCF chain (`Projections!EBIT` references the post-litigation margin). What was wrong, and has been fixed, is that two *secondary* outputs -- the growth-vs-margin sensitivity grid and the reverse-DCF margin solve -- skipped that deduction and used the pre-litigation 65.1% figure directly as the EBIT driver. See `CHANGELOG.md`.
- Tax rate 16.30% (re-based to the FY2026A actual effective rate; the old version assumed 17.5%).
- Diluted shares: 1,872mm, period-end as-converted (9/30/2026) plus a hand-computed treasury-stock-method addition for options/RSUs/performance shares -- not Visa's own quarterly weighted-average diluted count. See `CHANGELOG.md` for the exact build.
- WACC of 8.49%: risk-free rate 5.29% (10-year Treasury, 9/30/2026, FRED), equity risk premium 4.14% (Damodaran, 2026-09-01 estimate), beta 0.80 (Yahoo Finance weekly returns, 5-year window -- see the beta sensitivity above), credit spread 0.625% (approximate -- see `CHANGELOG.md`).
- All three sensitivity tables are live formulas, not a frozen Excel Data Table: WACC vs. terminal growth, WACC vs. exit multiple, and a growth(CAGR) vs. margin grid.
- Bull and bear cases run on the *same* glide-path engine as the base case (duplicated Projections columns with shifted growth/margin inputs, not a simplified formula) -- they differ from the base case only in assumptions, not mechanics.

### Figures

`python make_figures.py` rebuilds every image in `images/` from the cached values in `V_DCF_Model.xlsx` (needs `openpyxl`, `matplotlib`, `numpy`, `Pillow`). After changing inputs, open and save the workbook in Excel first so the cached values are current.

### Known issues (still open)

- **Credit spread is approximate** (0.625%, interpolated between two rating buckets) and Visa's Aa3/AA- rating itself could not be confirmed from a primary agency document. Debt is ~3% of the capital structure, so the effect on WACC is small either way.
- **Beta choice is the single biggest lever on the conclusion** -- see above. Not resolved here.
- **Terminal value is about 79% of enterprise value**, so the result is very sensitive to WACC and terminal growth (see the sensitivity tables).
- **Forward margin:** the base case's effective reported margin is ~61.5% (65.1% ex-litigation less a 3.6% litigation assumption, the FY2023-FY2026 average), about 0.3 points above FY2026A's actual 61.2%.
- **The growth-vs-margin sensitivity grid is a simplification**: it swaps the actual declining glide path for a flat CAGR so the two axes can be solved independently in closed form (the bull/base/bear cases above do not have this limitation). Stated directly on the Sensitivity tab.
- Formatting inconsistencies and typos may remain.

*Educational project. Not investment advice.*
