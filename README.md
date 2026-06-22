# OncoNova Therapeutics — Oncology Pipeline rNPV Valuation Model

**File:** `Pre_Revenue_Biotech_Oncology_rNPV_Model.xlsx`
**Builder script:** `build_model.py` (Python + openpyxl)

An illustrative, **educational** investment-banking–style risk-adjusted NPV (rNPV)
valuation model for a hypothetical pre-revenue oncology biotech with three pipeline
assets at three different stages. It demonstrates how bankers build biotech pipeline
valuations, scenario analysis, and M&A / transaction analysis for a corporate
development audience.

> ⚠️ **Disclaimer:** OncoNova Therapeutics is fictional. Every assumption is
> hypothetical and directionally illustrative only — not investment advice.

---

## How to open

Open the `.xlsx` in **Microsoft Excel** (recommended) or Google Sheets / LibreOffice
Calc. No macros or add-ins are used. The model is 100% formula-driven; on first open,
let the application recalculate.

To regenerate the file from source:

```bash
pip install openpyxl
python3 build_model.py
```

## How to change scenarios

- **Master switch:** `Summary` tab, **yellow cell `C5`** → dropdown
  `Downside / Base / Upside`. This drives **every** assumption and output in the
  workbook via the `Scenario Manager` ACTIVE column (`INDEX/MATCH` on the selector).
- Illustrative outputs (Base case): **pipeline rNPV ≈ $577mm**, **implied value
  ≈ $7.3/share** (Downside ≈ $1.3, Upside ≈ $21.1).

## Where to change key assumptions

| You want to change… | Go to… |
|---|---|
| PoS, launch year, peak penetration, price, gross-to-net, dev cost, discount rate, tax, cash, shares, etc. (per scenario) | **Scenario Manager** (blue cells in the Downside / Base / Upside columns) |
| Epidemiology / addressable patients | **Market Assumptions** |
| Phase timelines, phase costs, PoS benchmarks | **Clinical Assumptions** |
| Revenue ramp curve, R&D spend phasing | each **Program** tab (blue input rows) |
| Standalone vs acquired G&A, synergies | **G&A Build** (mode toggle) |
| NOL usability (Full / Partial / None) | **Tax & NOLs** |
| Deal premium, synergy multiple, CVR / licensing terms | **Transaction Analysis** |

**Color legend:** 🔵 Blue = hardcoded input · 🟢 Green = link from another tab ·
⚫ Black = formula · 🔴 Red = external/market-data placeholder ·
🟡 Yellow fill = selector / toggle.

## What to review first

1. **Summary** — exec output, scenario selector, pipeline table, valuation bridge.
2. **rNPV Summary** — sum-of-the-parts by asset → equity value per share.
3. **Program A / B / C** — the engine: market → P&L → FCF → rNPV by year.
4. **Sensitivity Analysis** — two-way tables on the key value drivers.
5. **Transaction Analysis** — max supportable price, premiums, CVR & licensing.
6. **Checks** — model-integrity checks (all should read **OK** / **ALL OK**).

## How the valuation works (rNPV)

For each program and year: `Eligible patients → penetration ramp → treated patients
→ gross sales → net sales → P&L → unlevered FCF → discounted → probability-weighted`.

- **Discount factor** = `1 / (1+r)^n`, n measured from 2026.
- **Default risk treatment (flag = 1):** every cash flow is probability-weighted by
  cumulative PoS (textbook *expected-NPV*).
- **Alternative (flag = 0, on Scenario Manager):** all committed R&D is treated as
  **unrisked** cost and only commercial cash flow is risk-adjusted — more conservative,
  and for very early / expensive assets it can drive a program's rNPV **negative**
  (a deliberate teaching point). A fully granular model would risk-adjust each phase's
  cost by its own probability of being reached.

## Limitations of this illustrative model

- All inputs (PoS, pricing, epidemiology, comps, precedents, licensing) are **stylized
  placeholders**, not sourced market data.
- The explicit forecast ends in **2045**, which truncates the commercial life of the
  latest-launching asset (ONV-303) — it is intentionally shown as a marginal,
  option-like asset under Base assumptions.
- Sensitivity tables are **formula-driven** from each program's commercial-PV and
  R&D-PV components; the discount-rate and launch-delay axes use a duration-based
  approximation (labeled on the tab) rather than a full per-cell model re-run.
- The side-by-side scenario table on `rNPV Summary` scales the live ACTIVE pipeline by
  an illustrative factor; for a fully independent re-run, switch the master selector.
- Program-level tax is simplified for transparency; consolidated NOLs live on
  `Tax & NOLs`.
- No VBA/macros; no D&A or capex modeled (immaterial for this illustration).

## Workbook tabs (21)

Cover · Model Guide · Summary · Scenario Manager · Pipeline Overview ·
Market Assumptions · Clinical Assumptions · Program A (ONV-101) · Program B (ONV-202) ·
Program C (ONV-303) · R&D Build · G&A Build · Tax & NOLs · rNPV Summary ·
Transaction Analysis · Sensitivity Analysis · Public Comps · Precedent Transactions ·
Licensing Benchmarks · Sources & Notes · Checks
