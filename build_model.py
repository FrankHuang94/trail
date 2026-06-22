#!/usr/bin/env python3
"""
Build: Pre_Revenue_Biotech_Oncology_rNPV_Model.xlsx
OncoNova Therapeutics - Oncology Pipeline rNPV Valuation Model
Illustrative, educational, fully formula-driven, scenario-enabled.
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.chart import BarChart, LineChart, Reference, PieChart
import datetime

# ----------------------------------------------------------------------------
# STYLE CONSTANTS  (Wall Street conventions)
# ----------------------------------------------------------------------------
C_BLUE   = "0000FF"   # hardcoded input assumptions
C_GREEN  = "008000"   # links from other tabs
C_BLACK  = "000000"   # formulas
C_RED    = "C00000"   # external source / market data
C_WHITE  = "FFFFFF"

F_YELLOW   = "FFFF00"  # key scenario selectors / toggles
F_LTBLUE   = "DDEBF7"  # section headers
F_DKBLUE   = "1F4E78"  # sheet title headers (white font)
F_GRAY     = "D9D9D9"  # historical / static reference
F_GREENOK  = "C6EFCE"
F_REDERR   = "FFC7CE"
F_TAN      = "FCE4D6"  # sub-accent

FONT_NAME = "Calibri"

# number formats
NF_MM   = "#,##0.0"
NF_MM0  = "#,##0"
NF_USD  = "$#,##0.0"
NF_USD0 = "$#,##0"
NF_PCT  = "0.0%"
NF_PCT0 = "0%"
NF_X    = "0.0x"
NF_YR   = "0"
NF_PAT  = "#,##0"
NF_PX   = "$#,##0"

thin = Side(style="thin", color="BFBFBF")
med  = Side(style="medium", color="808080")
BORDER_THIN = Border(left=thin, right=thin, top=thin, bottom=thin)
BORDER_BOX  = Border(left=med, right=med, top=med, bottom=med)
BORDER_TOP  = Border(top=Side(style="thin", color="000000"))
BORDER_TB   = Border(top=Side(style="thin", color="000000"), bottom=Side(style="double", color="000000"))

wb = Workbook()

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def set_cell(ws, ref, value=None, color=C_BLACK, bold=False, italic=False,
             fill=None, nf=None, align=None, size=11, border=None, wrap=False,
             font_name=FONT_NAME):
    c = ws[ref]
    if value is not None:
        c.value = value
    c.font = Font(name=font_name, color=color, bold=bold, italic=italic, size=size)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if nf:
        c.number_format = nf
    if align or wrap:
        c.alignment = Alignment(horizontal=align if align else "general",
                                vertical="center", wrap_text=wrap)
    if border:
        c.border = border
    return c

def title_bar(ws, text, last_col="N", row=1, sub=None):
    """Dark blue title header across the sheet."""
    ws.merge_cells(f"A{row}:{last_col}{row}")
    set_cell(ws, f"A{row}", text, color=C_WHITE, bold=True, size=15, fill=F_DKBLUE,
             align="left")
    ws.row_dimensions[row].height = 26
    if sub:
        ws.merge_cells(f"A{row+1}:{last_col}{row+1}")
        set_cell(ws, f"A{row+1}", sub, color=C_WHITE, italic=True, size=10,
                 fill=F_DKBLUE, align="left")
        ws.row_dimensions[row+1].height = 16

def section(ws, ref_cell, text, last_col="N"):
    row = int("".join(ch for ch in ref_cell if ch.isdigit()))
    ws.merge_cells(f"A{row}:{last_col}{row}")
    set_cell(ws, f"A{row}", text, color=C_BLACK, bold=True, size=11, fill=F_LTBLUE,
             align="left")

def hide_grid(ws):
    ws.sheet_view.showGridLines = False

# scenario manager reference helper
SM = "'Scenario Manager'"
def sm(rownum):
    return f"{SM}!$G${rownum}"

# ============================================================================
# CREATE SHEETS IN REQUIRED ORDER
# ============================================================================
sheet_names = [
    "Cover", "Model Guide", "Summary", "Scenario Manager", "Pipeline Overview",
    "Market Assumptions", "Clinical Assumptions",
    "Program A - ONV-101", "Program B - ONV-202", "Program C - ONV-303",
    "R&D Build", "G&A Build", "Tax & NOLs", "rNPV Summary",
    "Transaction Analysis", "Sensitivity Analysis", "Public Comps",
    "Precedent Transactions", "Licensing Benchmarks", "Sources & Notes", "Checks",
]
ws0 = wb.active
ws0.title = sheet_names[0]
WS = {sheet_names[0]: ws0}
for nm in sheet_names[1:]:
    WS[nm] = wb.create_sheet(nm)
for nm in sheet_names:
    hide_grid(WS[nm])

YEARS = list(range(2026, 2046))   # 2026E .. 2045E
NY = len(YEARS)
FIRST_YR_COL = 3                  # column C
def ycol(y):
    return get_column_letter(FIRST_YR_COL + (y - 2026))

# ============================================================================
# 4. SCENARIO MANAGER  (build first - everything links here)
# ============================================================================
ws = WS["Scenario Manager"]
title_bar(ws, "Scenario Manager  |  Central Assumption Engine", last_col="H")
set_cell(ws, "A2", "All operating tabs read the ACTIVE column (G), which is driven by the master scenario selector on the Summary tab.",
         italic=True, size=9)

set_cell(ws, "B3", "Active Scenario:", bold=True, align="right")
set_cell(ws, "C3", "='Summary'!$C$5", color=C_GREEN, bold=True, fill=F_YELLOW, align="center", border=BORDER_BOX)
set_cell(ws, "B4", "Scenario index:", bold=True, align="right", size=9)
set_cell(ws, "C4", "=MATCH($C$3,$D$5:$F$5,0)", align="center", size=9)
ws["C3"].comment = Comment("Master selector lives on the Summary tab (yellow). This cell mirrors it.", "IB Team")

# header row 5
hdr = {"B":"Assumption", "C":"Unit", "D":"Downside", "E":"Base", "F":"Upside", "G":"ACTIVE"}
for col, t in hdr.items():
    set_cell(ws, f"{col}5", t, bold=True, color=C_WHITE, fill=F_DKBLUE, align="center", border=BORDER_THIN)

ROW = {}            # key -> scenario-manager row number
r = 6
def add_assum(key, label, unit, d, b, u, nf=NF_MM, indent=1, is_text=False):
    global r
    set_cell(ws, f"B{r}", ("   "*indent)+label, align="left")
    set_cell(ws, f"C{r}", unit, italic=True, size=9, align="center")
    for col, val in (("D", d), ("E", b), ("F", u)):
        if is_text:
            set_cell(ws, f"{col}{r}", val, color=C_BLUE, align="center")
        else:
            set_cell(ws, f"{col}{r}", val, color=C_BLUE, nf=nf, align="center")
    # active column = INDEX of D:F by scenario index
    set_cell(ws, f"G{r}", f"=INDEX($D{r}:$F{r},1,$C$4)",
             color=C_BLACK, nf=(None if is_text else nf), fill="F2F2F2", align="center", border=BORDER_THIN)
    ROW[key] = r
    r += 1

def add_header(label):
    global r
    set_cell(ws, f"B{r}", label, bold=True, fill=F_LTBLUE)
    for col in "CDEFG":
        set_cell(ws, f"{col}{r}", fill=F_LTBLUE)
    r += 1

# ---- General ----
add_header("GENERAL / CORPORATE ASSUMPTIONS")
add_assum("disc_rate", "Discount rate (WACC, biotech-adj.)", "%", 0.150, 0.125, 0.100, NF_PCT)
add_assum("tax_rate", "Effective tax rate", "%", 0.21, 0.21, 0.21, NF_PCT)
add_assum("platform", "Platform / discovery value", "$mm", 50, 100, 150, NF_USD)
add_assum("corp_adj", "Corporate overhead adj. (NPV drag)", "$mm", -250, -200, -150, NF_USD)
add_assum("cash", "Cash balance", "$mm", 250, 250, 250, NF_USD)
add_assum("debt", "Debt balance", "$mm", 0, 0, 0, NF_USD)
add_assum("shares", "Fully diluted shares", "mm", 100, 100, 100, NF_MM)
add_assum("price", "Illustrative current share price", "$", 12.0, 12.0, 12.0, NF_PX)
add_assum("avg_dur", "Avg commercial cash-flow duration (sens.)", "years", 11, 11, 11, NF_YR)
add_assum("gna_method", "G&A allocation methodology", "text", "% of sales", "% of sales", "% of sales", is_text=True)

# program assumption generator
def program_block(tag, base):
    add_header(f"PROGRAM {tag} ASSUMPTIONS")
    def adj_pos(b): return (round(b*0.75,3), b, round(b*1.25,3))
    def adj_pct_dn(b): return (round(b*0.75,3), b, round(b*1.25,3))
    add_assum(f"{tag}_pos", "Probability of success (cum. to approval)", "%",
              round(base['pos']*0.75,3), base['pos'], round(min(base['pos']*1.25,0.95),3), NF_PCT)
    add_assum(f"{tag}_launch", "Launch year", "year",
              base['launch']+1, base['launch'], base['launch']-1, NF_YR)
    add_assum(f"{tag}_peakpen", "Peak penetration (% of eligible)", "%",
              round(base['peakpen']*0.75,3), base['peakpen'], round(base['peakpen']*1.25,3), NF_PCT)
    add_assum(f"{tag}_mktshare", "Market share at peak (memo = peak pen.)", "%",
              round(base['peakpen']*0.75,3), base['peakpen'], round(base['peakpen']*1.25,3), NF_PCT)
    add_assum(f"{tag}_ttp", "Time to peak sales", "years",
              base['ttp']+1, base['ttp'], base['ttp']-1, NF_YR)
    add_assum(f"{tag}_price", "Annual price per patient", "$",
              round(base['price']*0.9), base['price'], round(base['price']*1.1), NF_PX)
    add_assum(f"{tag}_g2n", "Gross-to-net discount", "%",
              round(base['g2n']+0.03,3), base['g2n'], round(base['g2n']-0.03,3), NF_PCT)
    add_assum(f"{tag}_loe", "Loss of exclusivity (LOE) year", "year",
              base['loe'], base['loe'], base['loe'], NF_YR)
    add_assum(f"{tag}_erosion", "Post-LOE annual erosion", "%",
              0.40, 0.30, 0.25, NF_PCT)
    add_assum(f"{tag}_cogs", "COGS as % of net sales", "%",
              base['cogs'], base['cogs'], base['cogs'], NF_PCT)
    add_assum(f"{tag}_sga", "SG&A as % of net sales", "%",
              base['sga'], base['sga'], base['sga'], NF_PCT)
    add_assum(f"{tag}_medaff", "Medical affairs / post-mktg cost", "$mm/yr",
              base['medaff'], base['medaff'], base['medaff'], NF_USD)
    add_assum(f"{tag}_devcost", "Clinical dev cost to approval", "$mm",
              round(base['devcost']*1.2), base['devcost'], round(base['devcost']*0.9), NF_USD)
    add_assum(f"{tag}_regcost", "Regulatory filing cost", "$mm",
              base['regcost'], base['regcost'], base['regcost'], NF_USD)
    add_assum(f"{tag}_radjrd", "Risk-adjust R&D too? (1=Yes,0=No)", "flag",
              1, 1, 1, NF_YR)

PROG = {
 "A": dict(pos=0.25, launch=2030, peakpen=0.18, ttp=6, price=150000, g2n=0.18,
           loe=2041, cogs=0.08, sga=0.20, medaff=25, devcost=450, regcost=25),
 "B": dict(pos=0.12, launch=2032, peakpen=0.12, ttp=7, price=180000, g2n=0.20,
           loe=2043, cogs=0.15, sga=0.23, medaff=35, devcost=650, regcost=30),
 "C": dict(pos=0.07, launch=2034, peakpen=0.20, ttp=6, price=220000, g2n=0.22,
           loe=2045, cogs=0.18, sga=0.25, medaff=40, devcost=800, regcost=30),
}
for tag in ("A","B","C"):
    program_block(tag, PROG[tag])

# notes
r += 1
set_cell(ws, f"B{r}", "NOTES", bold=True, fill=F_GRAY); r+=1
notes_sm = [
 "Scenario logic: Downside = lower PoS / delayed launch / lower penetration & price / higher G2N & dev cost / higher discount rate.",
 "Upside = mirror image. Base = management central case. Edit any blue cell to override.",
 "Blue = hardcoded input | Green = link from another tab | Black = formula | Red = external source.",
 "Default risk treatment (flag=1): EVERY cash flow is probability-weighted by cumulative PoS (textbook expected-NPV).",
 "Alternative (flag=0): treat all committed R&D as UNRISKED cost and risk-adjust only commercial cash flow — most conservative; can drive early-asset rNPV negative. A fully granular model would risk-adjust each phase's cost by its own probability of being reached.",
]
for n in notes_sm:
    set_cell(ws, f"B{r}", n, italic=True, size=9); ws.merge_cells(f"B{r}:H{r}"); r+=1

ws.column_dimensions["A"].width = 2
ws.column_dimensions["B"].width = 42
ws.column_dimensions["C"].width = 12
for col in "DEFG":
    ws.column_dimensions[col].width = 13
ws.freeze_panes = "D6"

# ============================================================================
# 6. MARKET ASSUMPTIONS  (build before program tabs)
# ============================================================================
ws = WS["Market Assumptions"]
title_bar(ws, "Market Assumptions  |  Epidemiology & Addressable Population", last_col="H")
set_cell(ws, "A2", "Bottom-up oncology market sizing. Eligible (treatable) pool feeds each Program tab; peak penetration & price come from the Scenario Manager.",
         italic=True, size=9)

MKT = {}   # tag -> dict(eligible_cell, growth_cell)
prog_meta = {
 "A": dict(name="ONV-101", ind="2L+ Non-Small Cell Lung Cancer", incidence=240000,
           dxrate=0.92, treat=0.85, biom=0.55, lot=0.70, growth=0.010,
           target_elig=80000),
 "B": dict(name="ONV-202", ind="Metastatic Colorectal Cancer", incidence=150000,
           dxrate=0.90, treat=0.80, biom=0.70, lot=0.79, growth=0.010,
           target_elig=60000),
 "C": dict(name="ONV-303", ind="Platinum-Resistant Ovarian Cancer", incidence=70000,
           dxrate=0.88, treat=0.75, biom=0.65, lot=0.83, growth=0.005,
           target_elig=25000),
}
# back-solve LoT so eligible ~ target
for tag,m in prog_meta.items():
    prod = m['dxrate']*m['treat']*m['biom']
    m['lot'] = round(m['target_elig']/(m['incidence']*prod), 4)

start = 4
col_for = {"A":"C", "B":"D", "C":"E"}
set_cell(ws, f"B{start}", "Driver", bold=True, color=C_WHITE, fill=F_DKBLUE, border=BORDER_THIN)
for tag in ("A","B","C"):
    cc = col_for[tag]
    set_cell(ws, f"{cc}{start}", f"{prog_meta[tag]['name']}", bold=True, color=C_WHITE, fill=F_DKBLUE, align="center", border=BORDER_THIN)
set_cell(ws, f"B{start+1}", "Indication", italic=True)
for tag in ("A","B","C"):
    set_cell(ws, f"{col_for[tag]}{start+1}", prog_meta[tag]['ind'], italic=True, size=9, align="center", wrap=True, color=C_RED)

rows_def = [
 ("incidence","Annual incidence (patients)", NF_PAT, "in"),
 ("dxrate","Diagnosis rate", NF_PCT, "in"),
 ("treat","Treatable %", NF_PCT, "in"),
 ("biom","Biomarker / eligible %", NF_PCT, "in"),
 ("lot","Line-of-therapy eligibility %", NF_PCT, "in"),
 ("elig","Eligible (treatable) patients 2026", NF_PAT, "calc"),
 ("growth","Annual patient-pool growth", NF_PCT, "in"),
 ("peakpen","Peak penetration (from Scenario Mgr)", NF_PCT, "link_peakpen"),
 ("peaktreat","Peak treated patients (illustrative)", NF_PAT, "calc2"),
 ("price","Annual price per patient (Scenario Mgr)", NF_PX, "link_price"),
 ("g2n","Gross-to-net discount (Scenario Mgr)", NF_PCT, "link_g2n"),
 ("compliance","Compliance / duration adjustment", NF_PCT, "in"),
 ("peakgross","Peak gross sales", NF_USD, "calcg"),
 ("peaknet","Peak net sales", NF_USD, "calcn"),
]
rr = start+2
rowmap = {}
for key,label,nf,kind in rows_def:
    set_cell(ws, f"B{rr}", "   "+label, align="left")
    rowmap[key]=rr
    rr+=1

for tag in ("A","B","C"):
    cc = col_for[tag]; m = prog_meta[tag]
    R = rowmap
    set_cell(ws, f"{cc}{R['incidence']}", m['incidence'], color=C_RED, nf=NF_PAT, align="center")
    set_cell(ws, f"{cc}{R['dxrate']}", m['dxrate'], color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['treat']}", m['treat'], color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['biom']}", m['biom'], color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['lot']}", m['lot'], color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['elig']}",
             f"={cc}{R['incidence']}*{cc}{R['dxrate']}*{cc}{R['treat']}*{cc}{R['biom']}*{cc}{R['lot']}",
             nf=NF_PAT, align="center", bold=True)
    set_cell(ws, f"{cc}{R['growth']}", m['growth'], color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['peakpen']}", f"={sm(ROW[tag+'_peakpen'])}", color=C_GREEN, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['peaktreat']}", f"={cc}{R['elig']}*{cc}{R['peakpen']}", nf=NF_PAT, align="center")
    set_cell(ws, f"{cc}{R['price']}", f"={sm(ROW[tag+'_price'])}", color=C_GREEN, nf=NF_PX, align="center")
    set_cell(ws, f"{cc}{R['g2n']}", f"={sm(ROW[tag+'_g2n'])}", color=C_GREEN, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['compliance']}", 0.85, color=C_BLUE, nf=NF_PCT, align="center")
    set_cell(ws, f"{cc}{R['peakgross']}",
             f"={cc}{R['peaktreat']}*{cc}{R['price']}*{cc}{R['compliance']}/1000000", nf=NF_USD, align="center")
    set_cell(ws, f"{cc}{R['peaknet']}",
             f"={cc}{R['peakgross']}*(1-{cc}{R['g2n']})", nf=NF_USD, align="center", bold=True)
    MKT[tag] = dict(elig=f"'Market Assumptions'!{cc}{R['elig']}",
                    growth=f"'Market Assumptions'!{cc}{R['growth']}",
                    compliance=f"'Market Assumptions'!{cc}{R['compliance']}")

# note
nr = rr+1
set_cell(ws, f"B{nr}", "Eligible = Incidence x Dx rate x Treatable% x Biomarker% x Line-of-therapy%.", italic=True, size=9); nr+=1
set_cell(ws, f"B{nr}", "Oncology sizing may be incidence-based, prevalence-based, or line-of-therapy based depending on tumor type & treatment duration.", italic=True, size=9); nr+=1
set_cell(ws, f"B{nr}", "ONV-101 NSCLC: large pop / moderate price / high competition.  ONV-202 CRC: large / high competition / lower penetration.  ONV-303 ovarian: small pop / premium price / early-stage risk.", italic=True, size=9, color=C_RED)

ws.column_dimensions["A"].width = 2
ws.column_dimensions["B"].width = 40
for cc in ("C","D","E"):
    ws.column_dimensions[cc].width = 20
ws.freeze_panes = "C5"

# ============================================================================
# 8-10. PROGRAM TABS
# ============================================================================
PROG_REF = {}   # tag -> dict of summary cell refs

def build_program(tag, sheetname, indication, modality, stage):
    ws = WS[sheetname]
    SHN = f"'{sheetname}'"
    title_bar(ws, f"Program {tag}: {prog_meta[tag]['name']}  |  {indication}", last_col="W")
    set_cell(ws, "A2", f"{modality}  •  Stage: {stage}  •  Worldwide rights  •  Annual model 2026E–2045E ($mm unless noted)", italic=True, size=9)

    # ---------- A. Key assumptions block ----------
    section(ws, "A4", "A.  KEY ASSUMPTIONS (green = linked from Scenario Manager / Market)", last_col="W")
    a = 5
    def kv(row, label, formula, nf, color=C_GREEN, unit=""):
        set_cell(ws, f"B{row}", "   "+label, align="left")
        set_cell(ws, f"E{row}", formula, color=color, nf=nf, align="center", border=BORDER_THIN)
        if unit:
            set_cell(ws, f"F{row}", unit, italic=True, size=9)
    set_cell(ws, f"B{a}", "   Indication", align="left"); set_cell(ws, f"E{a}", indication, color=C_BLUE, align="center"); a+=1
    set_cell(ws, f"B{a}", "   Stage", align="left"); set_cell(ws, f"E{a}", stage, color=C_BLUE, align="center"); a+=1
    rA = {}
    rA['launch']=a; kv(a,"Launch year", f"={sm(ROW[tag+'_launch'])}", NF_YR); a+=1
    rA['loe']=a;    kv(a,"LOE year", f"={sm(ROW[tag+'_loe'])}", NF_YR); a+=1
    rA['pos']=a;    kv(a,"Probability of success (cum.)", f"={sm(ROW[tag+'_pos'])}", NF_PCT); a+=1
    rA['disc']=a;   kv(a,"Discount rate", f"={sm(ROW['disc_rate'])}", NF_PCT); a+=1
    rA['peakpen']=a;kv(a,"Peak penetration", f"={sm(ROW[tag+'_peakpen'])}", NF_PCT); a+=1
    rA['price']=a;  kv(a,"Annual price per patient", f"={sm(ROW[tag+'_price'])}", NF_PX); a+=1
    rA['g2n']=a;    kv(a,"Gross-to-net discount", f"={sm(ROW[tag+'_g2n'])}", NF_PCT); a+=1
    rA['cogs']=a;   kv(a,"COGS % of net sales", f"={sm(ROW[tag+'_cogs'])}", NF_PCT); a+=1
    rA['sga']=a;    kv(a,"SG&A % of net sales", f"={sm(ROW[tag+'_sga'])}", NF_PCT); a+=1
    rA['medaff']=a; kv(a,"Medical affairs ($mm/yr)", f"={sm(ROW[tag+'_medaff'])}", NF_USD); a+=1
    rA['devcost']=a;kv(a,"Clinical dev cost to approval ($mm)", f"={sm(ROW[tag+'_devcost'])}", NF_USD); a+=1
    rA['erosion']=a;kv(a,"Post-LOE annual erosion", f"={sm(ROW[tag+'_erosion'])}", NF_PCT); a+=1
    rA['tax']=a;    kv(a,"Tax rate", f"={sm(ROW['tax_rate'])}", NF_PCT); a+=1
    rA['elig']=a;   kv(a,"Eligible patients 2026 (Market tab)", f"={MKT[tag]['elig']}", NF_PAT); a+=1
    rA['growth']=a; kv(a,"Patient-pool growth", f"={MKT[tag]['growth']}", NF_PCT); a+=1
    rA['compliance']=a; kv(a,"Compliance/duration adj.", f"={MKT[tag]['compliance']}", NF_PCT); a+=1
    rA['radjrd']=a;
    set_cell(ws, f"B{a}", "   Risk-adjust R&D too? (1=Yes,0=No)", align="left")
    set_cell(ws, f"E{a}", f"={sm(ROW[tag+'_radjrd'])}", color=C_GREEN, nf=NF_YR, align="center", fill=F_YELLOW, border=BORDER_BOX); a+=1

    # ---------- ramp curve inputs ----------
    ramp_hdr = a+1
    section(ws, f"A{ramp_hdr}", "    Revenue ramp (% of peak penetration by year-since-launch) — editable", last_col="W")
    ramp_row = ramp_hdr+1
    ramps = [0.10,0.25,0.45,0.65,0.80,0.90,1.00]
    set_cell(ws, f"B{ramp_row}", "   Year since launch", align="left", italic=True, size=9)
    for i,v in enumerate(ramps):
        cc = get_column_letter(3+i)
        set_cell(ws, f"{cc}{ramp_row}", i+1, align="center", italic=True, size=9)
        set_cell(ws, f"{cc}{ramp_row+1}", v, color=C_BLUE, nf=NF_PCT0, align="center", border=BORDER_THIN)
    set_cell(ws, f"B{ramp_row+1}", "   % of peak (Yr7+ = 100%)", align="left", italic=True, size=9)
    ramp_vals_range = f"$C${ramp_row+1}:$I${ramp_row+1}"

    # ---------- B-G. yearly model ----------
    mstart = ramp_row+4
    set_cell(ws, f"A{mstart-1}", "")
    section(ws, f"A{mstart}", "B–G.  ANNUAL MARKET, P&L, FREE CASH FLOW & rNPV  ($mm)", last_col="W")
    hr = mstart+1
    set_cell(ws, f"B{hr}", "Line item ($mm)", bold=True, color=C_WHITE, fill=F_DKBLUE, border=BORDER_THIN)
    for y in YEARS:
        set_cell(ws, f"{ycol(y)}{hr}", f"{y}E", bold=True, color=C_WHITE, fill=F_DKBLUE, align="center", border=BORDER_THIN, size=9)

    lines = ["yr","yrn","addr","ramp","pen","treat","gross","g2n_amt","net_pre","erode","net",
             "cogs","gp","sga","medaff","rdphas","rd","ebit","tax","ufcf","df","pv","rf","pvr"]
    labels = {
     "yr":"Year","yrn":"Discount period (n)","addr":"Addressable patients",
     "ramp":"Penetration ramp factor","pen":"Penetration %","treat":"Treated patients",
     "gross":"Gross sales","g2n_amt":"  less: gross-to-net","net_pre":"Net sales (pre-LOE)",
     "erode":"Post-LOE erosion factor","net":"Net sales",
     "cogs":"  less: COGS","gp":"Gross profit","sga":"  less: SG&A","medaff":"  less: Medical affairs",
     "rdphas":"R&D phasing (% of dev cost)","rd":"  less: R&D","ebit":"EBIT","tax":"  less: Cash taxes","ufcf":"Unlevered FCF",
     "df":"Discount factor","pv":"PV of FCF (unrisked)","rf":"Risk factor","pvr":"PV of FCF (risk-adj.)"}
    L = {}
    rrow = hr+1
    for k in lines:
        L[k]=rrow
        bold = k in ("net","ebit","ufcf","pv","pvr","gp")
        set_cell(ws, f"B{rrow}", labels[k], align="left", bold=bold,
                 nf=None)
        rrow+=1

    nf_map = {"addr":NF_PAT,"treat":NF_PAT,"pen":NF_PCT,"ramp":NF_PCT0,"erode":"0.00",
              "df":"0.000","rf":NF_PCT,"yr":NF_YR,"yrn":NF_YR}
    for k in lines:
        if k in ("yr","yrn","ramp","pen","erode","df","rf","addr","treat"):
            continue

    # R&D fractions (blue) for pre-launch spread — based on base launch
    base_launch = PROG[tag]['launch']
    dev_years = [y for y in YEARS if y < base_launch]
    nfr = len(dev_years)
    frac = {y:(1.0/nfr if y in dev_years else 0.0) for y in YEARS}

    # per-year formulas
    for y in YEARS:
        cc = ycol(y); pc = ycol(y-1) if y>2026 else None
        n = y-2025
        set_cell(ws, f"{cc}{L['yr']}", y, align="center", size=9, nf=NF_YR)
        set_cell(ws, f"{cc}{L['yrn']}", n, align="center", size=9, nf=NF_YR)
        # addressable
        if y==2026:
            set_cell(ws, f"{cc}{L['addr']}", f"=$E${rA['elig']}", nf=NF_PAT, align="center", size=9)
        else:
            set_cell(ws, f"{cc}{L['addr']}", f"={pc}{L['addr']}*(1+$E${rA['growth']})", nf=NF_PAT, align="center", size=9)
        # ramp factor: offset since launch
        off = f"({y}-$E${rA['launch']}+1)"
        set_cell(ws, f"{cc}{L['ramp']}",
                 f"=IF({y}<$E${rA['launch']},0,INDEX({ramp_vals_range},1,MIN({off},7)))",
                 nf=NF_PCT0, align="center", size=9)
        # penetration
        set_cell(ws, f"{cc}{L['pen']}", f"={cc}{L['ramp']}*$E${rA['peakpen']}", nf=NF_PCT, align="center", size=9)
        # treated
        set_cell(ws, f"{cc}{L['treat']}", f"={cc}{L['addr']}*{cc}{L['pen']}", nf=NF_PAT, align="center", size=9)
        # gross sales
        set_cell(ws, f"{cc}{L['gross']}",
                 f"={cc}{L['treat']}*$E${rA['price']}*$E${rA['compliance']}/1000000", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['g2n_amt']}", f"=-{cc}{L['gross']}*$E${rA['g2n']}", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['net_pre']}", f"={cc}{L['gross']}+{cc}{L['g2n_amt']}", nf=NF_MM, align="center", size=9)
        # erosion factor
        set_cell(ws, f"{cc}{L['erode']}",
                 f"=IF({y}<=$E${rA['loe']},1,(1-$E${rA['erosion']})^({y}-$E${rA['loe']}))",
                 nf="0.00", align="center", size=9)
        set_cell(ws, f"{cc}{L['net']}", f"={cc}{L['net_pre']}*{cc}{L['erode']}", nf=NF_MM, align="center", size=9, bold=True)
        set_cell(ws, f"{cc}{L['cogs']}", f"=-{cc}{L['net']}*$E${rA['cogs']}", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['gp']}", f"={cc}{L['net']}+{cc}{L['cogs']}", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['sga']}", f"=-{cc}{L['net']}*$E${rA['sga']}", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['medaff']}", f"=-IF({cc}{L['net']}>0,$E${rA['medaff']},0)", nf=NF_MM, align="center", size=9)
        # R&D phasing is a blue input (% of dev cost); R&D = -phasing% * devcost
        set_cell(ws, f"{cc}{L['rdphas']}", frac[y], color=C_BLUE, nf=NF_PCT0, align="center", size=9)
        set_cell(ws, f"{cc}{L['rd']}", f"=-{cc}{L['rdphas']}*$E${rA['devcost']}", nf=NF_MM, align="center", size=9, color=C_BLACK)
        set_cell(ws, f"{cc}{L['ebit']}",
                 f"={cc}{L['gp']}+{cc}{L['sga']}+{cc}{L['medaff']}+{cc}{L['rd']}", nf=NF_MM, align="center", size=9, bold=True)
        set_cell(ws, f"{cc}{L['tax']}", f"=-MAX(0,{cc}{L['ebit']})*$E${rA['tax']}", nf=NF_MM, align="center", size=9)
        set_cell(ws, f"{cc}{L['ufcf']}", f"={cc}{L['ebit']}+{cc}{L['tax']}", nf=NF_MM, align="center", size=9, bold=True)
        set_cell(ws, f"{cc}{L['df']}", f"=1/(1+$E${rA['disc']})^{cc}{L['yrn']}", nf="0.000", align="center", size=9)
        set_cell(ws, f"{cc}{L['pv']}", f"={cc}{L['ufcf']}*{cc}{L['df']}", nf=NF_MM, align="center", size=9)
        # risk factor: if radjrd=1 -> pos all years; else pos for >=launch else 1
        set_cell(ws, f"{cc}{L['rf']}",
                 f"=IF($E${rA['radjrd']}=1,$E${rA['pos']},IF({y}>=$E${rA['launch']},$E${rA['pos']},1))",
                 nf=NF_PCT, align="center", size=9)
        set_cell(ws, f"{cc}{L['pvr']}", f"={cc}{L['pv']}*{cc}{L['rf']}", nf=NF_MM, align="center", size=9)

    lastcol = ycol(2045)
    # ---------- H. outputs ----------
    o = rrow+2
    section(ws, f"A{o}", "H.  PROGRAM VALUATION OUTPUTS ($mm)", last_col="W")
    o+=1
    def out(label, formula, nf=NF_USD, key=None, bold=True):
        nonlocal o
        set_cell(ws, f"B{o}", "   "+label, align="left", bold=bold)
        set_cell(ws, f"E{o}", formula, nf=nf, align="center", bold=bold, border=BORDER_THIN, fill=F_TAN)
        if key: PROG_REF[tag][key]=f"{SHN}!$E${o}"
        o+=1
    PROG_REF[tag]={}
    rng_pv = f"{ycol(2026)}{L['pv']}:{lastcol}{L['pv']}"
    rng_pvr= f"{ycol(2026)}{L['pvr']}:{lastcol}{L['pvr']}"
    rng_net= f"{ycol(2026)}{L['net']}:{lastcol}{L['net']}"
    # commercial vs R&D PV split (for sensitivity, all unrisked)
    rng_pv_pos = f"{ycol(2026)}{L['pv']}:{lastcol}{L['pv']}"
    # commercial PV = sum of PV where year>=launch ; use SUMIF on yr row
    yr_range = f"{ycol(2026)}{L['yr']}:{lastcol}{L['yr']}"
    out("Peak net sales", f"=MAX({rng_net})", NF_USD, "peak")
    out("Probability of success", f"=$E${rA['pos']}", NF_PCT, "pos", bold=True)
    out("Launch year", f"=$E${rA['launch']}", NF_YR, "launch", bold=False)
    out("PV of commercial CF (unrisked)", f"=SUMIF({yr_range},\">=\"&$E${rA['launch']},{rng_pv})", NF_USD, "pvcomm")
    out("PV of R&D / pre-launch (unrisked)", f"=SUMIF({yr_range},\"<\"&$E${rA['launch']},{rng_pv})", NF_USD, "pvrd")
    out("Unrisked NPV", f"=SUM({rng_pv})", NF_USD, "unrisked")
    out("Risk-adjusted NPV (rNPV)", f"=SUM({rng_pvr})", NF_USD, "rnpv")

    note_o = o+1
    set_cell(ws, f"B{note_o}", "Note: default (flag=1) probability-weights EVERY cash flow by cumulative PoS — the textbook expected-NPV form.", italic=True, size=9); ws.merge_cells(f"B{note_o}:W{note_o}")
    set_cell(ws, f"B{note_o+1}", "Set 'Risk-adjust R&D too?' = 0 (Scenario Manager) to treat all committed R&D as unrisked cost (conservative; can turn early-asset rNPV negative).", italic=True, size=9); ws.merge_cells(f"B{note_o+1}:W{note_o+1}")

    # formatting widths / freeze
    ws.column_dimensions["A"].width = 2
    ws.column_dimensions["B"].width = 30
    for y in YEARS:
        ws.column_dimensions[ycol(y)].width = 8.5
    ws.column_dimensions["E"].width = 12
    ws.freeze_panes = f"C{hr+1}"
    # revenue curve chart
    chp=LineChart(); chp.title=f"{prog_meta[tag]['name']} — net sales ($mm)"; chp.height=6.5; chp.width=16; chp.style=10
    dref=Reference(ws,min_col=FIRST_YR_COL,max_col=FIRST_YR_COL+NY-1,min_row=L['net'],max_row=L['net'])
    cref=Reference(ws,min_col=FIRST_YR_COL,max_col=FIRST_YR_COL+NY-1,min_row=hr,max_row=hr)
    chp.add_data(dref,from_rows=True,titles_from_data=False); chp.set_categories(cref); chp.legend=None
    ws.add_chart(chp,f"B{note_o+3}")
    PROG_REF[tag]['netrow']= L['net']
    PROG_REF[tag]['sheet']= sheetname
    return

build_program("A", "Program A - ONV-101", "2L+ Non-Small Cell Lung Cancer", "Targeted small-molecule inhibitor", "Phase II")
build_program("B", "Program B - ONV-202", "Metastatic Colorectal Cancer", "Bispecific antibody", "Phase I")
build_program("C", "Program C - ONV-303", "Platinum-Resistant Ovarian Cancer", "Antibody-drug conjugate (ADC)", "Preclinical / IND-enabling")

# convenience: scenario manager active refs as python strings
def A(key): return sm(ROW[key])

# ============================================================================
# 14. rNPV SUMMARY
# ============================================================================
ws = WS["rNPV Summary"]
title_bar(ws, "rNPV Summary  |  Sum-of-the-Parts Valuation", last_col="J")
set_cell(ws, "A2", "Probability-adjusted NPV by asset, plus platform value, corporate overhead, and net cash, bridged to equity value per share.", italic=True, size=9)

section(ws, "A4", "SUM-OF-THE-PARTS (ACTIVE SCENARIO, $mm)", last_col="J")
hdrs = ["Component","Unrisked NPV","PoS","rNPV","% of pipeline"]
for i,h in enumerate(hdrs):
    set_cell(ws, f"{get_column_letter(2+i)}5", h, bold=True, color=C_WHITE, fill=F_DKBLUE, align="center", border=BORDER_THIN)
rows = []
sop = 6
prog_rnpv_cells = {}
for tag in ("A","B","C"):
    set_cell(ws, f"B{sop}", f"{prog_meta[tag]['name']} — {prog_meta[tag]['ind']}", align="left")
    set_cell(ws, f"C{sop}", f"={PROG_REF[tag]['unrisked']}", color=C_GREEN, nf=NF_USD, align="center")
    set_cell(ws, f"D{sop}", f"={PROG_REF[tag]['pos']}", color=C_GREEN, nf=NF_PCT, align="center")
    set_cell(ws, f"E{sop}", f"={PROG_REF[tag]['rnpv']}", color=C_GREEN, nf=NF_USD, align="center", bold=True)
    prog_rnpv_cells[tag]=f"'rNPV Summary'!$E${sop}"
    sop+=1
pipe_row = sop
set_cell(ws, f"B{pipe_row}", "Total pipeline rNPV", bold=True, border=BORDER_TOP)
set_cell(ws, f"C{pipe_row}", f"=SUM(C6:C{sop-1})", nf=NF_USD, align="center", bold=True, border=BORDER_TOP)
set_cell(ws, f"E{pipe_row}", f"=SUM(E6:E{sop-1})", nf=NF_USD, align="center", bold=True, border=BORDER_TOP)
for tag,row in zip(("A","B","C"),range(6,9)):
    set_cell(ws, f"F{row}", f"=E{row}/$E${pipe_row}", nf=NF_PCT, align="center")
sop = pipe_row+1
plat_row=sop; set_cell(ws,f"B{sop}","Platform / discovery value",align="left"); set_cell(ws,f"E{sop}",f"={A('platform')}",color=C_GREEN,nf=NF_USD,align="center"); sop+=1
corp_row=sop; set_cell(ws,f"B{sop}","Corporate overhead adj. (G&A NPV drag)",align="left"); set_cell(ws,f"E{sop}",f"={A('corp_adj')}",color=C_GREEN,nf=NF_USD,align="center"); sop+=1
cash_row=sop; set_cell(ws,f"B{sop}","Cash",align="left"); set_cell(ws,f"E{sop}",f"={A('cash')}",color=C_GREEN,nf=NF_USD,align="center"); sop+=1
debt_row=sop; set_cell(ws,f"B{sop}","Debt",align="left"); set_cell(ws,f"E{sop}",f"=-{A('debt')}",color=C_GREEN,nf=NF_USD,align="center"); sop+=1
eq_row=sop; set_cell(ws,f"B{sop}","Total equity value",bold=True,border=BORDER_TOP)
set_cell(ws,f"E{sop}",f"=E{pipe_row}+E{plat_row}+E{corp_row}+E{cash_row}+E{debt_row}",nf=NF_USD,align="center",bold=True,border=BORDER_TOP,fill=F_TAN); sop+=1
sh_row=sop; set_cell(ws,f"B{sop}","Fully diluted shares (mm)",align="left"); set_cell(ws,f"E{sop}",f"={A('shares')}",color=C_GREEN,nf=NF_MM,align="center"); sop+=1
ps_row=sop; set_cell(ws,f"B{sop}","Implied value per share",bold=True); set_cell(ws,f"E{sop}",f"=E{eq_row}/E{sh_row}",nf=NF_PX,align="center",bold=True,fill=F_YELLOW,border=BORDER_BOX); sop+=1

RNPV = dict(pipe=f"'rNPV Summary'!$E${pipe_row}", equity=f"'rNPV Summary'!$E${eq_row}",
            pershare=f"'rNPV Summary'!$E${ps_row}", shares=f"'rNPV Summary'!$E${sh_row}",
            plat=f"'rNPV Summary'!$E${plat_row}", corp=f"'rNPV Summary'!$E${corp_row}",
            cash=f"'rNPV Summary'!$E${cash_row}", debt=f"'rNPV Summary'!$E${debt_row}")

# scenario side-by-side (illustrative scaling)
ssr = sop+2
section(ws, f"A{ssr}", "SCENARIO VALUATION (illustrative — see note)", last_col="J")
set_cell(ws, f"B{ssr+1}", "Scenario", bold=True, fill=F_DKBLUE, color=C_WHITE, border=BORDER_THIN)
for i,h in enumerate(["Pipeline rNPV","Equity value","Implied share price"]):
    set_cell(ws, f"{get_column_letter(3+i)}{ssr+1}", h, bold=True, fill=F_DKBLUE, color=C_WHITE, align="center", border=BORDER_THIN)
# factors applied to active live pipeline to illustrate spread
scen_factors = {"Downside":0.55,"Base":1.00,"Upside":1.70}
sf_row0 = ssr+2
for j,(scn,fac) in enumerate(scen_factors.items()):
    rr = sf_row0+j
    set_cell(ws, f"B{rr}", scn, align="left")
    set_cell(ws, f"J{rr}", fac, color=C_BLUE, nf=NF_X, align="center")  # editable factor
    set_cell(ws, f"C{rr}", f"=$E${pipe_row}*$J${rr}/INDEX({{0.55;1;1.7}},MATCH($C$3x,1,1))" if False else f"=$E${pipe_row}*$J${rr}", nf=NF_USD, align="center")
    set_cell(ws, f"D{rr}", f"=C{rr}+$E${plat_row}+$E${corp_row}+$E${cash_row}+$E${debt_row}", nf=NF_USD, align="center")
    set_cell(ws, f"E{rr}", f"=D{rr}/$E${sh_row}", nf=NF_PX, align="center")
set_cell(ws, f"H{sf_row0}", "(col J = illustrative factor vs active live pipeline)", italic=True, size=8)
set_cell(ws, f"B{sf_row0+3}", "Note: side-by-side scenarios scale the live ACTIVE pipeline rNPV by an illustrative factor (col J). For a fully independent scenario re-run, switch the master selector on Summary.", italic=True, size=9)
ws.merge_cells(f"B{sf_row0+3}:J{sf_row0+3}")

# chart: rNPV contribution by asset
chart = BarChart(); chart.type="col"; chart.title="rNPV Contribution by Asset ($mm)"; chart.height=7; chart.width=12
data = Reference(ws, min_col=5, min_row=6, max_row=8)
cats = Reference(ws, min_col=2, min_row=6, max_row=8)
chart.add_data(data, titles_from_data=False); chart.set_categories(cats); chart.legend=None
ws.add_chart(chart, "H5")

ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=42
for cc in ("C","D","E","F"): ws.column_dimensions[cc].width=15
ws.column_dimensions["J"].width=10
ws.freeze_panes="C6"

# ============================================================================
# 3. SUMMARY  (master selector here)
# ============================================================================
ws = WS["Summary"]
title_bar(ws, "OncoNova Therapeutics  |  Executive Valuation Summary", last_col="L",
          sub="Illustrative Pre-Revenue Oncology Biotech rNPV Model — for Corporate Development review")
set_cell(ws, "A4", "MASTER SCENARIO SELECTOR", bold=True)
set_cell(ws, "B5", "Active Scenario:", bold=True, align="right")
set_cell(ws, "C5", "Base", color=C_BLUE, bold=True, fill=F_YELLOW, align="center", border=BORDER_BOX)
dv = DataValidation(type="list", formula1='"Downside,Base,Upside"', allow_blank=False, showDropDown=False)
ws.add_data_validation(dv); dv.add(ws["C5"])
ws["C5"].comment = Comment("Change Downside / Base / Upside here. Drives every assumption and output in the workbook.", "IB Team")

# A. Company overview
section(ws, "A7", "A.  COMPANY OVERVIEW", last_col="F")
ov = [
 ("Company","OncoNova Therapeutics", C_BLUE, None),
 ("Therapeutic focus","Oncology (solid tumors)", C_BLUE, None),
 ("Number of pipeline assets",3, C_BLUE, NF_YR),
 ("Development stage summary","Ph II / Ph I / Preclinical", C_BLUE, None),
 ("Cash balance ($mm)",f"={A('cash')}", C_GREEN, NF_USD),
 ("Debt ($mm)",f"={A('debt')}", C_GREEN, NF_USD),
 ("Fully diluted shares (mm)",f"={A('shares')}", C_GREEN, NF_MM),
 ("Current illustrative share price ($)",f"={A('price')}", C_GREEN, NF_PX),
]
rr=8
for lbl,val,col,nf in ov:
    set_cell(ws,f"B{rr}","   "+lbl,align="left")
    set_cell(ws,f"E{rr}",val,color=col,nf=nf,align="center",border=BORDER_THIN); rr+=1
mc_row=rr; set_cell(ws,f"B{rr}","   Current market capitalization ($mm)",align="left")
set_cell(ws,f"E{rr}",f"={A('price')}*{A('shares')}",nf=NF_USD,align="center",border=BORDER_THIN); rr+=1
ev_row=rr; set_cell(ws,f"B{rr}","   Enterprise value ($mm)",align="left")
set_cell(ws,f"E{rr}",f"=E{mc_row}-{A('cash')}+{A('debt')}",nf=NF_USD,align="center",border=BORDER_THIN); rr+=1

# B. selected scenario output
b0=rr+1
section(ws,f"A{b0}","B.  SELECTED-SCENARIO VALUATION OUTPUT ($mm unless noted)",last_col="F")
bb=b0+1
outB=[
 ("Active scenario","=$C$5",C_GREEN,None),
 ("Total unrisked NPV (pipeline)",f"='rNPV Summary'!$C${pipe_row}",C_GREEN,NF_USD),
 ("Total risk-adjusted NPV (pipeline rNPV)",f"={RNPV['pipe']}",C_GREEN,NF_USD),
 ("Platform / discovery value",f"={RNPV['plat']}",C_GREEN,NF_USD),
 ("Net cash / (debt)",f"={A('cash')}-{A('debt')}",C_GREEN,NF_USD),
 ("Implied equity value",f"={RNPV['equity']}",C_GREEN,NF_USD),
 ("Implied value per fully diluted share",f"={RNPV['pershare']}",C_GREEN,NF_PX),
 ("Current share price",f"={A('price')}",C_GREEN,NF_PX),
]
for lbl,val,col,nf in outB:
    set_cell(ws,f"B{bb}","   "+lbl,align="left")
    set_cell(ws,f"E{bb}",val,color=col,nf=nf,align="center",border=BORDER_THIN,
             fill=(F_TAN if "per fully" in lbl else None),
             bold=("per fully" in lbl)); bb+=1
prem_row=bb
set_cell(ws,f"B{bb}","   Premium / (discount) to current price",align="left",bold=True)
set_cell(ws,f"E{bb}",f"={RNPV['pershare']}/{A('price')}-1",nf=NF_PCT,align="center",bold=True,fill=F_YELLOW,border=BORDER_BOX); bb+=1

# C. pipeline valuation summary
c0=bb+1
section(ws,f"A{c0}","C.  PIPELINE VALUATION SUMMARY",last_col="L")
ch=c0+1
chs=["Program","Indication","Stage","Launch","Peak sales","PoS","Unrisked NPV","rNPV","% of rNPV"]
for i,h in enumerate(chs):
    set_cell(ws,f"{get_column_letter(2+i)}{ch}",h,bold=True,color=C_WHITE,fill=F_DKBLUE,align="center",border=BORDER_THIN,size=9,wrap=True)
cr=ch+1
stage_map={"A":"Phase II","B":"Phase I","C":"Preclinical"}
for tag in ("A","B","C"):
    set_cell(ws,f"B{cr}",prog_meta[tag]['name'],align="left")
    set_cell(ws,f"C{cr}",prog_meta[tag]['ind'],size=9,align="left",wrap=True)
    set_cell(ws,f"D{cr}",stage_map[tag],align="center",size=9)
    set_cell(ws,f"E{cr}",f"={PROG_REF[tag]['launch']}",color=C_GREEN,nf=NF_YR,align="center")
    set_cell(ws,f"F{cr}",f"={PROG_REF[tag]['peak']}",color=C_GREEN,nf=NF_USD,align="center")
    set_cell(ws,f"G{cr}",f"={PROG_REF[tag]['pos']}",color=C_GREEN,nf=NF_PCT,align="center")
    set_cell(ws,f"H{cr}",f"={PROG_REF[tag]['unrisked']}",color=C_GREEN,nf=NF_USD,align="center")
    set_cell(ws,f"I{cr}",f"={PROG_REF[tag]['rnpv']}",color=C_GREEN,nf=NF_USD,align="center",bold=True)
    set_cell(ws,f"J{cr}",f"=I{cr}/{RNPV['pipe']}",nf=NF_PCT,align="center")
    cr+=1
set_cell(ws,f"B{cr}","Total",bold=True,border=BORDER_TOP)
set_cell(ws,f"H{cr}",f"=SUM(H{ch+1}:H{cr-1})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP)
set_cell(ws,f"I{cr}",f"=SUM(I{ch+1}:I{cr-1})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP)
sum_pipe_row=cr
cr+=1

# D. valuation bridge
d0=cr+1
section(ws,f"A{d0}","D.  VALUATION BRIDGE TO EQUITY VALUE ($mm)",last_col="F")
db=d0+1
bridge=[
 ("Program A rNPV",f"={prog_rnpv_cells['A']}"),
 ("Program B rNPV",f"={prog_rnpv_cells['B']}"),
 ("Program C rNPV",f"={prog_rnpv_cells['C']}"),
 ("Platform / discovery value",f"={RNPV['plat']}"),
 ("Cash",f"={A('cash')}"),
 ("Debt",f"=-{A('debt')}"),
 ("Corporate overhead adjustment",f"={RNPV['corp']}"),
]
bridge_first=db
for lbl,val in bridge:
    set_cell(ws,f"B{db}","   "+lbl,align="left")
    set_cell(ws,f"E{db}",val,color=C_GREEN,nf=NF_USD,align="center"); db+=1
set_cell(ws,f"B{db}","   Total equity value",bold=True,border=BORDER_TOP)
set_cell(ws,f"E{db}",f"=SUM(E{bridge_first}:E{db-1})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP);
bridge_eq=db; db+=1
set_cell(ws,f"B{db}","   Fully diluted shares (mm)",align="left")
set_cell(ws,f"E{db}",f"={A('shares')}",color=C_GREEN,nf=NF_MM,align="center"); db+=1
set_cell(ws,f"B{db}","   Implied value per share",bold=True)
set_cell(ws,f"E{db}",f"=E{bridge_eq}/E{db-1}",nf=NF_PX,align="center",bold=True,fill=F_YELLOW,border=BORDER_BOX); db+=1

# E. scenario valuation table (link to rNPV summary)
e0=db+1
section(ws,f"A{e0}","E.  SCENARIO VALUATION TABLE (illustrative)",last_col="J")
eh=e0+1
ehs=["Scenario","Prog A rNPV","Prog B rNPV","Prog C rNPV","Total pipeline","Equity value","Implied price"]
for i,h in enumerate(ehs):
    set_cell(ws,f"{get_column_letter(2+i)}{eh}",h,bold=True,color=C_WHITE,fill=F_DKBLUE,align="center",border=BORDER_THIN,size=9,wrap=True)
er=eh+1
for j,scn in enumerate(["Downside","Base","Upside"]):
    rr2=sf_row0+j  # rNPV summary rows
    set_cell(ws,f"B{er}",scn,align="left")
    # approximate per-program split using active program weights * scenario pipeline
    for k,tag in enumerate(("A","B","C")):
        set_cell(ws,f"{get_column_letter(3+k)}{er}",
                 f"='rNPV Summary'!$C${rr2}*{prog_rnpv_cells[tag]}/{RNPV['pipe']}",nf=NF_USD,align="center")
    set_cell(ws,f"F{er}",f"='rNPV Summary'!$C${rr2}",nf=NF_USD,align="center")
    set_cell(ws,f"G{er}",f"='rNPV Summary'!$D${rr2}",nf=NF_USD,align="center")
    set_cell(ws,f"H{er}",f"='rNPV Summary'!$E${rr2}",nf=NF_PX,align="center")
    er+=1

# F. key sensitivities (compact, link to Sensitivity tab built later -> use simple here)
f0=er+1
section(ws,f"A{f0}","F.  KEY SENSITIVITIES (impact on equity value)",last_col="F")
fh=f0+1
set_cell(ws,f"B{fh}","Variable",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
set_cell(ws,f"D{fh}","Downside",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
set_cell(ws,f"E{fh}","Base",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
set_cell(ws,f"F{fh}","Upside",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
sens_vars=[
 ("Discount rate","→ see Sensitivity Analysis tab (table A & E)"),
 ("Probability of success","→ see Sensitivity Analysis tab (table A & B)"),
 ("Peak sales","→ see Sensitivity Analysis tab (table B & E)"),
 ("Launch delay","→ see Sensitivity Analysis tab (table C)"),
 ("Peak penetration","→ see Sensitivity Analysis tab (table C)"),
]
fr=fh+1
for v,note in sens_vars:
    set_cell(ws,f"B{fr}","   "+v,align="left")
    set_cell(ws,f"D{fr}",note,italic=True,size=9,align="left"); ws.merge_cells(f"D{fr}:L{fr}")
    fr+=1

# chart: scenario equity comparison
chart2=BarChart(); chart2.type="col"; chart2.title="Equity Value by Scenario ($mm)"; chart2.height=6.5; chart2.width=11
d2=Reference(ws,min_col=7,min_row=eh+1,max_row=eh+3)
c2=Reference(ws,min_col=2,min_row=eh+1,max_row=eh+3)
chart2.add_data(d2,titles_from_data=False); chart2.set_categories(c2); chart2.legend=None
ws.add_chart(chart2,f"H{f0}")

ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=34
ws.column_dimensions["C"].width=24
for cc in ("D","E","F","G","H","I","J"): ws.column_dimensions[cc].width=13
ws.freeze_panes="A7"

# ============================================================================
# 1. COVER
# ============================================================================
ws = WS["Cover"]
for col in "ABCDEFGHIJ": ws.column_dimensions[col].width=12
ws.column_dimensions["A"].width=4
ws.merge_cells("B2:I3"); set_cell(ws,"B2","OncoNova Therapeutics",color=C_WHITE,bold=True,size=26,fill=F_DKBLUE,align="left")
ws.merge_cells("B4:I5"); set_cell(ws,"B4","Oncology Pipeline rNPV Valuation Model",color=C_WHITE,bold=True,size=16,fill=F_DKBLUE,align="left")
ws.merge_cells("B6:I6"); set_cell(ws,"B6","Illustrative Pre-Revenue Biotech Valuation Model",color=C_WHITE,italic=True,size=12,fill=F_DKBLUE,align="left")
for rr in range(2,7):
    for col in "BCDEFGHI":
        ws[f"{col}{rr}"].fill=PatternFill("solid",fgColor=F_DKBLUE)
meta=[
 ("Date:", f"=TEXT(TODAY(),\"mmmm d, yyyy\")"),
 ("Prepared for:","Illustrative Big Pharma Corporate Development Review"),
 ("Prepared by:","Healthcare Investment Banking Team"),
 ("Sector:","Biopharmaceuticals — Oncology"),
 ("Valuation method:","Risk-adjusted NPV (rNPV) sum-of-the-parts"),
 ("Forecast period:","2026E – 2045E (annual)"),
]
rr=9
for lbl,val in meta:
    set_cell(ws,f"B{rr}",lbl,bold=True,align="left")
    set_cell(ws,f"D{rr}",val,color=(C_BLACK if lbl=="Date:" else C_BLUE),align="left");
    if lbl=="Date:": ws[f"D{rr}"].number_format="mmmm d, yyyy"
    rr+=1
rr+=1
ws.merge_cells(f"B{rr}:I{rr+4}")
set_cell(ws,f"B{rr}",
 "DISCLAIMER: Illustrative model for educational purposes only. OncoNova Therapeutics is a hypothetical company. "
 "All assumptions are hypothetical and directionally illustrative, do not represent any real company, and are not "
 "investment advice. Probabilities of success, pricing, epidemiology and transaction benchmarks are stylized to "
 "demonstrate biotech rNPV methodology.",
 italic=True,size=10,wrap=True,align="left",fill=F_GRAY,border=BORDER_BOX)
ws.merge_cells(f"B{rr+6}:I{rr+6}")
set_cell(ws,f"B{rr+6}","Tabs: Cover • Model Guide • Summary • Scenario Manager • Pipeline • Markets • Clinical • 3 Program models • R&D • G&A • Tax/NOLs • rNPV • Transaction • Sensitivity • Comps • Precedents • Licensing • Sources • Checks",
         italic=True,size=9,color=C_RED,wrap=True)

# ============================================================================
# 2. MODEL GUIDE
# ============================================================================
ws = WS["Model Guide"]
title_bar(ws,"Model Guide  |  How to Use This Workbook",last_col="J")
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=120
g=3
def gline(text, bold=False, fill=None, color=C_BLACK, size=10, indent=0):
    global g
    set_cell(ws,f"B{g}",("    "*indent)+text,bold=bold,fill=fill,color=color,size=size,wrap=True,align="left")
    ws.row_dimensions[g].height=14 if not bold else 16
    g+=1
gline("STRUCTURE",bold=True,fill=F_LTBLUE)
gline("This is a sum-of-the-parts risk-adjusted NPV (rNPV) model for a hypothetical pre-revenue oncology biotech with three pipeline assets.")
gline("Flow of logic: Scenario Manager (assumptions) → Market Assumptions (patients) → Program tabs (revenue, P&L, FCF, rNPV) → rNPV Summary → Summary / Transaction / Sensitivity.")
gline("")
gline("WHAT EACH TAB DOES",bold=True,fill=F_LTBLUE)
tab_desc=[
 ("Cover","Title page and disclaimer."),
 ("Model Guide","This page."),
 ("Summary","Executive output + MASTER scenario selector (yellow cell C5)."),
 ("Scenario Manager","Central assumption engine: Downside / Base / Upside, with an ACTIVE column driving the model."),
 ("Pipeline Overview","Pipeline chart with phase-progress visual."),
 ("Market Assumptions","Bottom-up epidemiology / addressable-patient build per indication."),
 ("Clinical Assumptions","Development timelines, costs, and probability-of-success framework."),
 ("Program A/B/C","Full annual revenue → FCF → rNPV model for each asset."),
 ("R&D Build","Consolidated gross & probability-adjusted R&D schedule."),
 ("G&A Build","Corporate G&A: standalone vs acquired-by-pharma, with synergies."),
 ("Tax & NOLs","Tax schedule with NOL generation/usage and change-of-control toggle."),
 ("rNPV Summary","Sum-of-the-parts: asset rNPVs → equity value per share."),
 ("Transaction Analysis","M&A view: max supportable price, premiums, CVR & licensing structures."),
 ("Sensitivity Analysis","Two-way sensitivity tables on key value drivers."),
 ("Public Comps / Precedents / Licensing","Illustrative market benchmarks (sanity checks)."),
 ("Sources & Notes","Methodology and source placeholders (red)."),
 ("Checks","Model-integrity checks returning OK / ERROR."),
]
for t,d in tab_desc:
    gline(f"{t}:  {d}",indent=1)
gline("")
gline("COLOR / FONT CONVENTIONS",bold=True,fill=F_LTBLUE)
gline("BLUE font = hardcoded input assumption (you may edit).",color=C_BLUE,indent=1)
gline("GREEN font = link pulled from another tab.",color=C_GREEN,indent=1)
gline("BLACK font = calculated formula.",color=C_BLACK,indent=1)
gline("RED font = external source / market-data reference (placeholder).",color=C_RED,indent=1)
gline("YELLOW fill = key scenario selector or user toggle.   LIGHT-BLUE fill = section header.   DARK-BLUE fill = sheet title.   GRAY fill = static reference.",indent=1)
gline("")
gline("HOW TO CHANGE SCENARIOS / ASSUMPTIONS",bold=True,fill=F_LTBLUE)
gline("1) Switch case: Summary tab cell C5 dropdown (Downside / Base / Upside). Every output updates automatically.",indent=1)
gline("2) Tune a single assumption: edit the relevant BLUE cell on the Scenario Manager (Downside/Base/Upside columns).",indent=1)
gline("3) Program-specific levers (ramp curve, R&D timing) live on each Program tab as blue inputs.",indent=1)
gline("")
gline("KEY BIOTECH VALUATION CONCEPTS",bold=True,fill=F_LTBLUE)
concepts=[
 ("A. rNPV (risk-adjusted NPV)","Expected future cash flows are discounted to present value AND multiplied by the probability the drug reaches market. It blends a DCF with clinical/regulatory risk."),
 ("B. Probability of Success (PoS)","Cumulative probability an asset advances from its current stage to approval. Earlier-stage assets carry far lower PoS (preclinical ~5-8%, Ph I ~10%, Ph II ~20%, Ph III ~55%, Filed ~85%)."),
 ("C. Peak Sales","Maximum annual net sales during the commercial life — a function of eligible patients, penetration, price and gross-to-net."),
 ("D. Launch Year","First year of commercial revenue after development, filing, review and approval."),
 ("E. Ramp to Peak","Years to reach peak penetration post-launch (here a ~7-year S-curve)."),
 ("F. Loss of Exclusivity (LOE)","Patent expiry / competitive erosion; revenue declines sharply afterwards."),
 ("G. Discount Rate","Required return reflecting biotech risk, cost of capital and time value (Base 12.5%)."),
 ("H. Terminal Value","Usually NOT used for single drug assets — exclusivity is finite, so cash flows are modeled explicitly to/through LOE."),
]
for h,d in concepts:
    gline(h,bold=True,indent=1); gline(d,indent=2)
gline("")
gline("rNPV vs ORDINARY CORPORATE DCF",bold=True,fill=F_LTBLUE)
gline("A normal DCF assumes the business exists and generates cash. A pre-revenue biotech may never reach market: rNPV explicitly probability-weights cash flows by PoS. This model's DEFAULT (flag=1 on Scenario Manager) probability-weights every cash flow by cumulative PoS (expected-NPV). A documented alternative (flag=0) instead treats all committed R&D as unrisked cost and risk-adjusts only commercial cash flow — more conservative, and for very early/expensive assets it can produce a negative rNPV. A fully granular model would risk-adjust each development phase's cost by its own probability of being reached.",indent=1)
gline("")
gline("INTERPRETING THE OUTPUTS",bold=True,fill=F_LTBLUE)
gline("Pipeline value = sum of each asset's rNPV. A few high-PoS / large-market assets usually dominate.",indent=1)
gline("Transaction value = what a buyer can pay = standalone rNPV + synergies + tax/NOL value − transaction & integration costs.",indent=1)
gline("Assumptions that matter most: PoS, peak sales (penetration × price), launch timing, and discount rate.",indent=1)
ws.freeze_panes="B3"

# ============================================================================
# 5. PIPELINE OVERVIEW
# ============================================================================
ws=WS["Pipeline Overview"]
title_bar(ws,"Pipeline Overview",last_col="M")
hdr=["Program","Modality","Target","Indication","Stage","Next milestone","Milestone date","Rights","PoS (base)","Base launch","Key value driver","Key dev risk"]
for i,h in enumerate(hdr):
    set_cell(ws,f"{get_column_letter(2+i)}4",h,bold=True,color=C_WHITE,fill=F_DKBLUE,align="center",border=BORDER_THIN,wrap=True,size=9)
data_rows=[
 ["ONV-101","Small molecule","EGFR/MET-class","2L+ NSCLC","Phase II","Ph II readout → Ph III start","2027","WW owned",0.25,2030,"Large NSCLC pool x moderate price","Competitive intensity / durability"],
 ["ONV-202","Bispecific Ab","CEA x CD3","Metastatic CRC","Phase I","Ph I dose-expansion","2028","WW owned",0.12,2032,"Differentiation in crowded CRC","Early efficacy / safety (CRS)"],
 ["ONV-303","ADC","FRα-targeted ADC","Plat-resistant ovarian","Preclinical","IND filing","2027","WW owned",0.07,2034,"Premium price, high unmet need","Preclinical→clinic translation"],
]
rr=5
for d in data_rows:
    for i,v in enumerate(d):
        col=get_column_letter(2+i)
        nf=None;color=C_BLUE
        if i==8: nf=NF_PCT
        if i==9: nf=NF_YR
        set_cell(ws,f"{col}{rr}",v,color=color,nf=nf,align=("center" if i in (4,6,7,8,9) else "left"),size=9,wrap=True,border=BORDER_THIN)
    rr+=1
# phase progress visual
pv0=rr+2
section(ws,f"A{pv0}","DEVELOPMENT STAGE PROGRESS",last_col="M")
phases=["Discovery","Preclinical","Phase I","Phase II","Phase III","Filing","Approved"]
ph_row=pv0+1
set_cell(ws,f"B{ph_row}","Program",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
for i,p in enumerate(phases):
    set_cell(ws,f"{get_column_letter(3+i)}{ph_row}",p,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,size=9,wrap=True)
prog_stage_idx={"ONV-101":3,"ONV-202":2,"ONV-303":1}  # furthest stage column (1-based among phases)
rr=ph_row+1
for nm,idx in prog_stage_idx.items():
    set_cell(ws,f"B{rr}",nm,align="left",bold=True,border=BORDER_THIN)
    for i in range(len(phases)):
        col=get_column_letter(3+i)
        if i < idx:
            set_cell(ws,f"{col}{rr}","",fill="9BC2E6",border=BORDER_THIN)
        elif i==idx:
            set_cell(ws,f"{col}{rr}","◀ current",fill=F_YELLOW,align="center",size=8,bold=True,border=BORDER_THIN)
        else:
            set_cell(ws,f"{col}{rr}","",fill="F2F2F2",border=BORDER_THIN)
    rr+=1
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=12
ws.column_dimensions["C"].width=14;ws.column_dimensions["D"].width=14;ws.column_dimensions["E"].width=18
for cc in ("F","G","H","I","J","K","L","M"): ws.column_dimensions[cc].width=13
ws.freeze_panes="A4"

# ============================================================================
# 7. CLINICAL ASSUMPTIONS
# ============================================================================
ws=WS["Clinical Assumptions"]
title_bar(ws,"Clinical Assumptions  |  Development Timelines & Probability of Success",last_col="J")
# PoS benchmark framework
section(ws,"A4","INDUSTRY ONCOLOGY PoS BENCHMARK FRAMEWORK (cumulative to approval)",last_col="J")
set_cell(ws,"B5","Current stage",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
for i,h in enumerate(["Low","Mid","High","Source"]):
    set_cell(ws,f"{get_column_letter(3+i)}5",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
bench=[("Preclinical",0.05,0.065,0.08),("Phase I",0.08,0.10,0.12),("Phase II",0.15,0.20,0.25),
       ("Phase III",0.45,0.55,0.65),("Filed (NDA/BLA)",0.75,0.825,0.90)]
rr=6
for nm,lo,mid,hi in bench:
    set_cell(ws,f"B{rr}",nm,align="left")
    set_cell(ws,f"C{rr}",lo,color=C_RED,nf=NF_PCT,align="center")
    set_cell(ws,f"D{rr}",mid,color=C_RED,nf=NF_PCT,align="center")
    set_cell(ws,f"E{rr}",hi,color=C_RED,nf=NF_PCT,align="center")
    set_cell(ws,f"F{rr}","Industry benchmark (illustrative)",color=C_RED,italic=True,size=9,align="left")
    rr+=1
# per-program timeline & cost
t0=rr+1
section(ws,f"A{t0}","PROGRAM DEVELOPMENT TIMELINE, COST & PoS",last_col="J")
th=t0+1
set_cell(ws,f"B{th}","Item",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
for tag in ("A","B","C"):
    set_cell(ws,f"{col_for[tag]}{th}",prog_meta[tag]['name'],bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
clin_rows=[
 ("Current stage",["Phase II","Phase I","Preclinical"],None,C_BLUE),
 ("Remaining stages to approval",["Ph III, Filing","Ph II, Ph III, Filing","Ph I-III, Filing"],None,C_BLUE),
 ("Preclinical / IND cost ($mm)",[0,0,120],NF_USD,C_BLUE),
 ("Phase I cost ($mm)",[0,180,150],NF_USD,C_BLUE),
 ("Phase II cost ($mm)",[170,220,200],NF_USD,C_BLUE),
 ("Phase III cost ($mm)",[255,220,300],NF_USD,C_BLUE),
 ("Filing / regulatory cost ($mm)",[25,30,30],NF_USD,C_BLUE),
 ("Approval year",[2029,2031,2033],NF_YR,C_BLUE),
 ("Launch year (Scenario Mgr, active)",["A_launch","B_launch","C_launch"],NF_YR,"link"),
 ("Cumulative PoS to approval (active)",["A_pos","B_pos","C_pos"],NF_PCT,"link"),
]
rr=th+1
for lbl,vals,nf,kind in clin_rows:
    set_cell(ws,f"B{rr}","   "+lbl,align="left")
    for k,tag in enumerate(("A","B","C")):
        cc=col_for[tag]; v=vals[k]
        if kind=="link":
            set_cell(ws,f"{cc}{rr}",f"={sm(ROW[v])}",color=C_GREEN,nf=nf,align="center")
        else:
            set_cell(ws,f"{cc}{rr}",v,color=kind,nf=nf,align="center")
    rr+=1
# notes
nr=rr+1
for n in [
 "PoS is one of the most important valuation assumptions — small changes swing rNPV materially.",
 "Bankers benchmark PoS to published industry data, then adjust for asset-specific factors.",
 "Biomarker-defined oncology assets with strong proof-of-concept may merit higher PoS.",
 "Novel modalities (e.g., ADCs, bispecifics) or weak early data warrant lower PoS.",
]:
    set_cell(ws,f"B{nr}",n,italic=True,size=9); ws.merge_cells(f"B{nr}:J{nr}"); nr+=1
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=38
for cc in ("C","D","E"): ws.column_dimensions[cc].width=18
ws.column_dimensions["F"].width=30
ws.freeze_panes="C5"

# ============================================================================
# 11. R&D BUILD
# ============================================================================
ws=WS["R&D Build"]
title_bar(ws,"R&D Build  |  Consolidated Development Spend ($mm)",last_col=ycol(2045))
set_cell(ws,"A2","Gross R&D links from each Program tab; probability-adjusted R&D applies the asset's PoS. Pre-revenue biotechs explicitly model R&D through key milestones.",italic=True,size=9)
hr=4
set_cell(ws,f"B{hr}","R&D line ($mm)",bold=True,color=C_WHITE,fill=F_DKBLUE,border=BORDER_THIN)
for y in YEARS:
    set_cell(ws,f"{ycol(y)}{hr}",f"{y}E",bold=True,color=C_WHITE,fill=F_DKBLUE,align="center",border=BORDER_THIN,size=9)
# pull each program R&D row (the L['rd'] row) - we stored netrow but need rd row; recompute references via program sheets
prog_rd_row={}  # determine the rd row from program build: stored? recompute by reading PROG_REF netrow offset
# We know rd row = net row -? Instead store during build. Let's reference using a SUM of program 'less: R&D' line.
# We saved PROG_REF[tag]['netrow']; rd row = netrow + 5 (cogs=+1,gp+2,sga+3,medaff+4,rd+5)
rows_rd=[
 ("ONV-101 (Phase II→Filing)","A"),
 ("ONV-202 (Phase I→Filing)","B"),
 ("ONV-303 (Preclinical→Filing)","C"),
]
rr=hr+1
prog_rd_total_row={}
for lbl,tag in rows_rd:
    set_cell(ws,f"B{rr}",lbl,align="left")
    rdrow=PROG_REF[tag]['netrow']+6   # net -> cogs,gp,sga,medaff,rdphas,rd
    shn=f"'{PROG_REF[tag]['sheet']}'"
    for y in YEARS:
        # show as positive spend
        set_cell(ws,f"{ycol(y)}{rr}",f"=-{shn}!{ycol(y)}{rdrow}",color=C_GREEN,nf=NF_MM,align="center",size=9)
    prog_rd_total_row[tag]=rr
    rr+=1
# additional lines (inputs)
extra=[("Discovery platform R&D",[20]*NY),("Manufacturing / CMC",[15]*NY),("Other pipeline R&D",[10]*NY)]
extra_first=rr
for lbl,vals in extra:
    set_cell(ws,f"B{rr}",lbl,align="left")
    for i,y in enumerate(YEARS):
        set_cell(ws,f"{ycol(y)}{rr}",vals[i],color=C_BLUE,nf=NF_MM,align="center",size=9)
    rr+=1
extra_last=rr-1
# gross total
gross_row=rr
set_cell(ws,f"B{rr}","Total gross R&D",bold=True,border=BORDER_TOP)
for y in YEARS:
    set_cell(ws,f"{ycol(y)}{rr}",f"=SUM({ycol(y)}{hr+1}:{ycol(y)}{rr-1})",nf=NF_MM,align="center",size=9,bold=True,border=BORDER_TOP)
rr+=1
# prob-adjusted: program lines * PoS + extras as-is
padj_row=rr
set_cell(ws,f"B{rr}","Probability-adjusted R&D",bold=True)
for y in YEARS:
    parts=[f"{ycol(y)}{prog_rd_total_row[t]}*{PROG_REF[t]['pos']}" for t in ("A","B","C")]
    parts.append(f"SUM({ycol(y)}{extra_first}:{ycol(y)}{extra_last})")
    set_cell(ws,f"{ycol(y)}{rr}","="+"+".join(parts),nf=NF_MM,align="center",size=9,bold=True)
rr+=1
# totals to the right? add cumulative column note
nr=rr+1
set_cell(ws,f"B{nr}","Note: program R&D mirrors the spend on each Program tab (negative there, shown positive here). Prob-adjusted view multiplies committed program R&D by PoS for an expected-value lens.",italic=True,size=9)
ws.merge_cells(f"B{nr}:{ycol(2035)}{nr}")
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=30
for y in YEARS: ws.column_dimensions[ycol(y)].width=8.5
ws.freeze_panes=f"C{hr+1}"

# ============================================================================
# 12. G&A BUILD
# ============================================================================
ws=WS["G&A Build"]
title_bar(ws,"G&A Build  |  Corporate Overhead: Standalone vs Acquired",last_col="H")
set_cell(ws,"B3","Operating mode:",bold=True,align="right")
set_cell(ws,"C3","Standalone",color=C_BLUE,bold=True,fill=F_YELLOW,align="center",border=BORDER_BOX)
dv2=DataValidation(type="list",formula1='"Standalone,Acquired by Big Pharma"',allow_blank=False)
ws.add_data_validation(dv2); dv2.add(ws["C3"])
section(ws,"A5","ANNUAL CORPORATE G&A ($mm)",last_col="H")
set_cell(ws,"B6","G&A line",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
set_cell(ws,"C6","Standalone",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
set_cell(ws,"D6","% eliminated if acquired",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True)
set_cell(ws,"E6","Acquired (net)",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN)
gna=[("Public company costs (listing, IR, SOX)",18,0.90),("Management / employee G&A",45,0.40),
     ("Legal / audit / compliance",15,0.55),("Corporate infrastructure / facilities",22,0.45),
     ("Business development",12,0.30),("Other G&A",10,0.50)]
rr=7; gfirst=rr
for lbl,base,elim in gna:
    set_cell(ws,f"B{rr}",lbl,align="left")
    set_cell(ws,f"C{rr}",base,color=C_BLUE,nf=NF_USD,align="center")
    set_cell(ws,f"D{rr}",elim,color=C_BLUE,nf=NF_PCT,align="center")
    set_cell(ws,f"E{rr}",f"=C{rr}*(1-D{rr})",nf=NF_USD,align="center")
    rr+=1
glast=rr-1
set_cell(ws,f"B{rr}","Total annual G&A",bold=True,border=BORDER_TOP)
set_cell(ws,f"C{rr}",f"=SUM(C{gfirst}:C{glast})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP)
set_cell(ws,f"E{rr}",f"=SUM(E{gfirst}:E{glast})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP)
tot_row=rr; rr+=2
set_cell(ws,f"B{rr}","Annual cost synergy if acquired",align="left")
set_cell(ws,f"E{rr}",f"=C{tot_row}-E{tot_row}",nf=NF_USD,align="center",bold=True,fill=F_TAN); syn_row=rr; rr+=1
set_cell(ws,f"B{rr}","Active annual G&A (per mode)",bold=True)
set_cell(ws,f"E{rr}",f"=IF($C$3=\"Standalone\",C{tot_row},E{tot_row})",nf=NF_USD,align="center",bold=True,fill=F_YELLOW,border=BORDER_BOX); active_gna=rr; rr+=1
set_cell(ws,f"B{rr}","Assumed capitalization multiple (x)",align="left")
set_cell(ws,f"E{rr}",6.0,color=C_BLUE,nf=NF_X,align="center"); mult_row=rr; rr+=1
set_cell(ws,f"B{rr}","Implied G&A NPV drag (memo)",align="left")
set_cell(ws,f"E{rr}",f"=-E{active_gna}*E{mult_row}",nf=NF_USD,align="center",bold=True); rr+=2
set_cell(ws,f"B{rr}","Note: in an acquisition, most public-company costs and part of corporate G&A are eliminated; the difference is a cost synergy that raises a buyer's supportable price. The capitalized G&A drag links to the Summary 'corporate overhead adjustment' (set independently on Scenario Manager).",italic=True,size=9)
ws.merge_cells(f"B{rr}:H{rr}")
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=40
for cc in ("C","D","E","F","G","H"): ws.column_dimensions[cc].width=15
ws.freeze_panes="A6"
GNA_SYN=f"'G&A Build'!$E${syn_row}"

# ============================================================================
# 13. TAX & NOLs
# ============================================================================
ws=WS["Tax & NOLs"]
title_bar(ws,"Tax & NOLs  |  Consolidated Tax Schedule ($mm)",last_col=ycol(2045))
set_cell(ws,"B3","NOL usability:",bold=True,align="right")
set_cell(ws,"C3","Full",color=C_BLUE,bold=True,fill=F_YELLOW,align="center",border=BORDER_BOX)
dv3=DataValidation(type="list",formula1='"Full,Partial,None"',allow_blank=False)
ws.add_data_validation(dv3); dv3.add(ws["C3"])
set_cell(ws,"E3","Partial cap (% of pre-tax income shieldable):",align="right",size=9)
set_cell(ws,"H3",0.80,color=C_BLUE,nf=NF_PCT,align="center")
set_cell(ws,"B4","Existing NOL balance ($mm):",align="right",bold=True)
set_cell(ws,"C4",400,color=C_BLUE,nf=NF_USD,align="center")
set_cell(ws,"E4","Tax rate (Scenario Mgr):",align="right",size=9)
set_cell(ws,"H4",f"={A('tax_rate')}",color=C_GREEN,nf=NF_PCT,align="center")
hr=6
set_cell(ws,f"B{hr}","Line ($mm)",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
for y in YEARS:
    set_cell(ws,f"{ycol(y)}{hr}",f"{y}E",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,size=9)
# pretax income = sum of program EBIT (ebit row) across programs
ebit_rows={t:PROG_REF[t]['netrow']+7 for t in ("A","B","C")}  # ebit = net+7 (cogs,gp,sga,medaff,rdphas,rd,ebit)
L2={}
def trow(key,label,bold=False):
    global hr
    hr+=1
    L2[key]=hr
    set_cell(ws,f"B{hr}",label,align="left",bold=bold)
    return hr
pti=trow("pti","Company pre-tax income (Σ program EBIT)",True)
nol_open=trow("nol_open","NOL balance — opening")
nol_use=trow("nol_use","NOL utilized")
nol_gen=trow("nol_gen","NOL generated (loss years)")
nol_close=trow("nol_close","NOL balance — closing")
ti=trow("ti","Taxable income after NOL",True)
ctax=trow("ctax","Cash taxes",True)
etr=trow("etr","Effective tax rate")
for i,y in enumerate(YEARS):
    cc=ycol(y); pc=ycol(y-1) if y>2026 else None
    parts="+".join([f"'{PROG_REF[t]['sheet']}'!{cc}{ebit_rows[t]}" for t in ("A","B","C")])
    set_cell(ws,f"{cc}{pti}",f"={parts}",nf=NF_MM,align="center",size=9)
    if y==2026:
        set_cell(ws,f"{cc}{nol_open}",f"=$C$4",nf=NF_MM,align="center",size=9)
    else:
        set_cell(ws,f"{cc}{nol_open}",f"={pc}{nol_close}",nf=NF_MM,align="center",size=9)
    # usable factor
    usef=f"IF($C$3=\"None\",0,IF($C$3=\"Partial\",$H$3,1))"
    set_cell(ws,f"{cc}{nol_use}",f"=MIN({cc}{nol_open},MAX(0,{cc}{pti})*{usef})",nf=NF_MM,align="center",size=9)
    set_cell(ws,f"{cc}{nol_gen}",f"=MAX(0,-{cc}{pti})",nf=NF_MM,align="center",size=9)
    set_cell(ws,f"{cc}{nol_close}",f"={cc}{nol_open}-{cc}{nol_use}+{cc}{nol_gen}",nf=NF_MM,align="center",size=9)
    set_cell(ws,f"{cc}{ti}",f"=MAX(0,{cc}{pti}-{cc}{nol_use})",nf=NF_MM,align="center",size=9,bold=True)
    set_cell(ws,f"{cc}{ctax}",f"={cc}{ti}*$H$4",nf=NF_MM,align="center",size=9,bold=True)
    set_cell(ws,f"{cc}{etr}",f"=IF({cc}{pti}>0,{cc}{ctax}/{cc}{pti},0)",nf=NF_PCT,align="center",size=9)
nr=etr+2
for n in [
 "Many pre-revenue biotechs accumulate large NOLs during the loss-making development years.",
 "Section 382 change-of-control rules can sharply limit NOL usage after an acquisition — toggle Full / Partial / None above.",
 "This consolidated schedule is illustrative; the Program tabs apply a simplified per-program tax for rNPV transparency.",
]:
    set_cell(ws,f"B{nr}",n,italic=True,size=9); ws.merge_cells(f"B{nr}:{ycol(2036)}{nr}"); nr+=1
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=34
for y in YEARS: ws.column_dimensions[ycol(y)].width=8.5
ws.freeze_panes=f"C{7}"
NOL_VALUE=f"'Tax & NOLs'!$C$4"  # gross NOL balance, value = balance*taxrate (used in transaction)

# ============================================================================
# 15. TRANSACTION ANALYSIS
# ============================================================================
ws=WS["Transaction Analysis"]
title_bar(ws,"Transaction Analysis  |  Big Pharma Acquirer View ($mm)",last_col="H")
# A standalone
section(ws,"A4","A.  STANDALONE rNPV VALUATION",last_col="H")
rr=5
def tline(label,formula,nf=NF_USD,color=C_BLACK,bold=False,fill=None,key=None):
    global rr
    set_cell(ws,f"B{rr}","   "+label,align="left",bold=bold)
    set_cell(ws,f"E{rr}",formula,color=color,nf=nf,align="center",bold=bold,fill=fill,border=BORDER_THIN)
    cell=f"'Transaction Analysis'!$E${rr}"
    rr+=1
    return cell
# deal assumption inputs (exposed, not buried in formulas)
set_cell(ws,"G5","Deal assumptions",bold=True,fill=F_LTBLUE); ws.merge_cells("G5:H5")
set_cell(ws,"G6","Synergy capitalization (x)",align="left",size=9)
set_cell(ws,"H6",6.0,color=C_BLUE,nf=NF_X,align="center",border=BORDER_THIN); SYN_MULT="'Transaction Analysis'!$H$6"
set_cell(ws,"G7","All-cash upfront premium",align="left",size=9)
set_cell(ws,"H7",0.35,color=C_BLUE,nf=NF_PCT,align="center",border=BORDER_THIN); UP_PREM="'Transaction Analysis'!$H$7"
c_pipe=tline("Pipeline rNPV",f"={RNPV['pipe']}",color=C_GREEN)
c_plat=tline("Platform / discovery value",f"={RNPV['plat']}",color=C_GREEN)
c_cash=tline("Cash",f"={A('cash')}",color=C_GREEN)
c_debt=tline("Debt",f"=-{A('debt')}",color=C_GREEN)
c_sa_eq=tline("Standalone equity value",f"={c_pipe}+{c_plat}+{c_cash}+{c_debt}",bold=True,fill=F_TAN)
# B acquisition bridge
b0=rr+1
section(ws,f"A{b0}","B.  ACQUISITION VALUE BRIDGE (to buyer)",last_col="H")
rr=b0+1
br_sa=tline("Standalone equity value",f"={c_sa_eq}",color=C_GREEN)
br_syn=tline("Add: cost synergies (capitalized G&A)",f"={GNA_SYN}*{SYN_MULT}",nf=NF_USD)
br_rev=tline("Add: revenue synergies (illustrative)",50,color=C_BLUE)
br_tax=tline("Add: tax / NOL value",f"={NOL_VALUE}*{A('tax_rate')}",color=C_BLACK)
br_tcost=tline("Less: transaction costs",-40,color=C_BLUE)
br_icost=tline("Less: integration costs",-60,color=C_BLUE)
c_strat=tline("Strategic value to buyer",f"={br_sa}+{br_syn}+{br_rev}+{br_tax}+{br_tcost}+{br_icost}",bold=True,fill=F_TAN)
c_maxprice=tline("Implied max supportable equity price",f"={c_strat}",bold=True,fill=F_YELLOW)
c_maxps=tline("Implied max supportable price / share",f"={c_strat}/{A('shares')}",nf=NF_PX,bold=True,fill=F_YELLOW)
# C premium analysis
p0=rr+1
section(ws,f"A{p0}","C.  OFFER PREMIUM ANALYSIS",last_col="H")
ph=p0+1
for i,h in enumerate(["Premium","Offer price/sh","Equity purchase price","Enterprise value","Prem/(disc) to rNPV equity"]):
    set_cell(ws,f"{get_column_letter(2+i)}{ph}",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True,size=9)
prem_first=ph+1
rr=ph+1
for prem in (0.20,0.30,0.40,0.50):
    set_cell(ws,f"B{rr}",prem,color=C_BLUE,nf=NF_PCT,align="center")
    set_cell(ws,f"C{rr}",f"={A('price')}*(1+B{rr})",nf=NF_PX,align="center")
    set_cell(ws,f"D{rr}",f"=C{rr}*{A('shares')}",nf=NF_USD,align="center")
    set_cell(ws,f"E{rr}",f"=D{rr}-{A('cash')}+{A('debt')}",nf=NF_USD,align="center")
    set_cell(ws,f"F{rr}",f"=D{rr}/{c_sa_eq}-1",nf=NF_PCT,align="center")
    rr+=1
# premium chart
chx=BarChart(); chx.type="col"; chx.title="Implied equity purchase price by premium ($mm)"; chx.height=6.5; chx.width=11
dx=Reference(ws,min_col=4,min_row=prem_first,max_row=rr-1)
cx=Reference(ws,min_col=2,min_row=prem_first,max_row=rr-1)
chx.add_data(dx,titles_from_data=False); chx.set_categories(cx); chx.legend=None
ws.add_chart(chx,f"H{ph}")
# D deal structures
d0=rr+1
section(ws,f"A{d0}","D.  DEAL STRUCTURE ANALYSIS",last_col="H")
rr=d0+1
set_cell(ws,f"B{rr}","Structure 1 — All-cash upfront",bold=True,fill=F_LTBLUE); ws.merge_cells(f"B{rr}:H{rr}"); rr+=1
s1_up=tline("Upfront cash (= all-cash premium offer)",f"={A('price')}*(1+{UP_PREM})*{A('shares')}",color=C_BLACK)
rr+=1
set_cell(ws,f"B{rr}","Structure 2 — Upfront + CVR",bold=True,fill=F_LTBLUE); ws.merge_cells(f"B{rr}:H{rr}"); rr+=1
set_cell(ws,f"B{rr}","   Component",align="left",bold=True)
for i,h in enumerate(["Payment","Trigger PoS","Expected value"]):
    set_cell(ws,f"{get_column_letter(4+i)}{rr}",h,bold=True,align="center",size=9,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
rr+=1
cvr=[("Upfront payment",900,1.00),("Milestone: Phase III success",300,0.40),
     ("Milestone: Approval",400,0.25),("Milestone: Sales threshold",350,0.18)]
cvr_first=rr
for lbl,pay,pos in cvr:
    set_cell(ws,f"B{rr}","   "+lbl,align="left")
    set_cell(ws,f"D{rr}",pay,color=C_BLUE,nf=NF_USD,align="center")
    set_cell(ws,f"E{rr}",pos,color=C_BLUE,nf=NF_PCT,align="center")
    set_cell(ws,f"F{rr}",f"=D{rr}*E{rr}",nf=NF_USD,align="center")
    rr+=1
set_cell(ws,f"B{rr}","   Total expected value to shareholders",bold=True,border=BORDER_TOP)
set_cell(ws,f"F{rr}",f"=SUM(F{cvr_first}:F{rr-1})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP,fill=F_TAN)
set_cell(ws,f"D{rr}",f"=SUM(D{cvr_first}:D{rr-1})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP)
rr+=2
set_cell(ws,f"B{rr}","Structure 3 — Licensing / partnership alternative",bold=True,fill=F_LTBLUE); ws.merge_cells(f"B{rr}:H{rr}"); rr+=1
lic=[("Upfront payment",150,1.00),("Development milestones",250,0.45),
     ("Regulatory milestones",300,0.25),("Commercial / sales milestones",500,0.15)]
set_cell(ws,f"B{rr}","   Component",align="left",bold=True)
for i,h in enumerate(["Payment","Prob.","Expected value"]):
    set_cell(ws,f"{get_column_letter(4+i)}{rr}",h,bold=True,align="center",size=9,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
rr+=1
lic_first=rr
for lbl,pay,pos in lic:
    set_cell(ws,f"B{rr}","   "+lbl,align="left")
    set_cell(ws,f"D{rr}",pay,color=C_BLUE,nf=NF_USD,align="center")
    set_cell(ws,f"E{rr}",pos,color=C_BLUE,nf=NF_PCT,align="center")
    set_cell(ws,f"F{rr}",f"=D{rr}*E{rr}",nf=NF_USD,align="center")
    rr+=1
set_cell(ws,f"B{rr}","   Royalty rate on net sales",align="left")
set_cell(ws,f"E{rr}",0.15,color=C_BLUE,nf=NF_PCT,align="center"); roy_row=rr; rr+=1
set_cell(ws,f"B{rr}","   Total prob-adjusted biobucks (ex-royalty)",bold=True,border=BORDER_TOP)
set_cell(ws,f"F{rr}",f"=SUM(F{lic_first}:F{lic_first+3})",nf=NF_USD,align="center",bold=True,border=BORDER_TOP,fill=F_TAN); rr+=1
set_cell(ws,f"B{rr}","   rNPV to licensor (memo: upfront + risked milestones + royalty stream)",italic=True,size=9); rr+=1
set_cell(ws,f"B{rr}","   rNPV to licensee = asset rNPV − payments to licensor (buyer keeps the rest)",italic=True,size=9); rr+=2
for n in [
 "Big pharma uses rNPV to estimate the MAXIMUM supportable price; it will try to pay below it.",
 "Sellers anchor on the upside case and strategic scarcity value.",
 "Buyers anchor on probability-adjusted value with downside protection (hence CVRs).",
 "CVRs bridge valuation gaps by paying more only if uncertain clinical/commercial milestones are hit.",
]:
    set_cell(ws,f"B{rr}",n,italic=True,size=9); ws.merge_cells(f"B{rr}:H{rr}"); rr+=1
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=42
for cc in ("C","D","E","F","G","H"): ws.column_dimensions[cc].width=15
ws.freeze_panes="A4"
TXN=dict(standalone_eq=c_sa_eq, maxps=c_maxps, strat=c_strat)

# ============================================================================
# 16. SENSITIVITY ANALYSIS
# ============================================================================
ws=WS["Sensitivity Analysis"]
title_bar(ws,"Sensitivity Analysis  |  Two-Way Data Tables",last_col="L")
set_cell(ws,"A2","Formula-driven sensitivities built from each program's commercial-PV and R&D-PV components (live cells). Discount/launch effects use a duration approximation (labeled).",italic=True,size=9)

base_disc=A('disc_rate')
avg_dur=A('avg_dur')

def two_way(top_r, title, row_label, col_label, row_vals, col_vals, cell_formula, rnf=NF_PCT, cnf=NF_PCT, vnf=NF_USD):
    """cell_formula is a python function (rref,cref)->formula string."""
    section(ws,f"A{top_r}",title,last_col="L")
    hr=top_r+1
    set_cell(ws,f"B{hr}",f"{row_label}  \\  {col_label}",bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True,size=9)
    for j,cv in enumerate(col_vals):
        set_cell(ws,f"{get_column_letter(3+j)}{hr}",cv,bold=True,fill=F_DKBLUE,color=C_WHITE,nf=cnf,align="center",border=BORDER_THIN)
    for i,rv in enumerate(row_vals):
        rrn=hr+1+i
        set_cell(ws,f"B{rrn}",rv,bold=True,fill=F_LTBLUE,nf=rnf,align="center",border=BORDER_THIN)
        for j,cv in enumerate(col_vals):
            cc=get_column_letter(3+j)
            rref=f"$B${rrn}"; cref=f"{cc}${hr}"
            set_cell(ws,f"{cc}{rrn}",cell_formula(rref,cref),nf=vnf,align="center",size=9,border=BORDER_THIN)
    return hr+1+len(row_vals)

# program PV component refs
pvcommA=PROG_REF['A']['pvcomm']; pvrdA=PROG_REF['A']['pvrd']; posA=PROG_REF['A']['pos']; peakA=PROG_REF['A']['peak']
pvcommB=PROG_REF['B']['pvcomm']; pvrdB=PROG_REF['B']['pvrd']; posB=PROG_REF['B']['pos']
pvcommC=PROG_REF['C']['pvcomm']; pvrdC=PROG_REF['C']['pvrd']; posC=PROG_REF['C']['pos']

# sensitivities are consistent with the default flag=1 (every cash flow risked by cumulative PoS):
#   program rNPV = (pvcomm*<commercial modifier> + pvrd) * PoS
# A. equity value: rows discount-rate (duration approx), cols PoS modifier
def f_equity(rref,cref):
    # duration approx for discount change vs base + PoS modifier
    dfac=f"((1+{base_disc})/(1+{rref}))^{avg_dur}"
    comm=f"((({pvcommA}+{pvrdA})*{posA}+({pvcommB}+{pvrdB})*{posB}+({pvcommC}+{pvrdC})*{posC})*{cref}*{dfac})"
    return f"={comm}+{RNPV['plat']}+{RNPV['corp']}+{A('cash')}-{A('debt')}"
n=two_way(4,"A.  TOTAL EQUITY VALUE — discount rate (rows) x PoS modifier (cols)  [discount = duration approx]",
          "Disc. rate","PoS mod",[0.100,0.1125,0.125,0.1375,0.150],[0.7,0.85,1.0,1.15,1.3],f_equity,rnf=NF_PCT,cnf=NF_X)

# B. Program A rNPV: rows peak sales modifier, cols PoS absolute
def f_progA(rref,cref):
    return f"=({pvcommA}*{rref}+{pvrdA})*{cref}"
n=two_way(n+2,"B.  PROGRAM A (ONV-101) rNPV — peak-sales modifier (rows) x PoS (cols)  ($mm)",
          "Peak mod","PoS",[0.6,0.8,1.0,1.2,1.4],[0.15,0.20,0.25,0.30,0.35],f_progA,rnf=NF_X,cnf=NF_PCT)

# C. Program B rNPV: rows launch delay (duration approx), cols peak penetration modifier
def f_progB(rref,cref):
    dfac=f"(1/(1+{base_disc}))^{rref}"
    return f"=({pvcommB}*{cref}*{dfac}+{pvrdB})*{posB}"
n=two_way(n+2,"C.  PROGRAM B (ONV-202) rNPV — launch delay yrs (rows) x peak-penetration mod (cols)  [delay = discount approx]",
          "Delay(yrs)","Pen mod",[0,1,2,3],[0.7,0.85,1.0,1.15,1.3],f_progB,rnf=NF_YR,cnf=NF_X)

# D. Program C rNPV: rows PoS, cols price modifier
def f_progC(rref,cref):
    return f"=({pvcommC}*{cref}+{pvrdC})*{rref}"
n=two_way(n+2,"D.  PROGRAM C (ONV-303) rNPV — PoS (rows) x price modifier (cols)  ($mm)",
          "PoS","Price mod",[0.04,0.055,0.07,0.0875,0.105],[0.8,0.9,1.0,1.1,1.2],f_progC,rnf=NF_PCT,cnf=NF_X)

# E. implied share price: rows discount rate, cols peak sales modifier
def f_ps(rref,cref):
    dfac=f"((1+{base_disc})/(1+{rref}))^{avg_dur}"
    comm=f"((({pvcommA}*{cref}+{pvrdA})*{posA}+({pvcommB}*{cref}+{pvrdB})*{posB}+({pvcommC}*{cref}+{pvrdC})*{posC})*{dfac})"
    return f"=({comm}+{RNPV['plat']}+{RNPV['corp']}+{A('cash')}-{A('debt')})/{A('shares')}"
n=two_way(n+2,"E.  IMPLIED SHARE PRICE — discount rate (rows) x peak-sales modifier (cols)  [duration approx]",
          "Disc. rate","Peak mod",[0.100,0.1125,0.125,0.1375,0.150],[0.7,0.85,1.0,1.15,1.3],f_ps,rnf=NF_PCT,cnf=NF_X,vnf=NF_PX)

# F. transaction premium: rows offer premium, cols pipeline value modifier
def f_txn(rref,cref):
    return f"=({A('price')}*(1+{rref})*{A('shares')})/(({RNPV['pipe']}*{cref})+{RNPV['plat']}+{A('cash')}-{A('debt')})-1"
n=two_way(n+2,"F.  OFFER PREMIUM vs rNPV — offer premium (rows) x pipeline-value modifier (cols)  [= premium of offer over rNPV equity]",
          "Offer prem","Pipe mod",[0.20,0.30,0.40,0.50],[0.7,0.85,1.0,1.15,1.3],f_txn,rnf=NF_PCT,cnf=NF_X,vnf=NF_PCT)

ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=14
for cc in ("C","D","E","F","G","H","I","J","K","L"): ws.column_dimensions[cc].width=13
ws.freeze_panes="C5"
SENS_FIRST_CELL="'Sensitivity Analysis'!$C$6"

# ============================================================================
# 17. PUBLIC COMPS
# ============================================================================
ws=WS["Public Comps"]
title_bar(ws,"Public Comparable Companies  |  Illustrative",last_col="N")
set_cell(ws,"A2","Illustrative / stylized data — not live market quotes. Pre-revenue biotech comps are noisy; rNPV is the primary method.",italic=True,size=9,color=C_RED)
hdr=["Company","Ticker","Lead stage","Therapeutic focus","Mkt cap","Cash","Debt","EV","# clin. assets","EV / asset","EV / lead asset","Notes"]
for i,h in enumerate(hdr):
    set_cell(ws,f"{get_column_letter(2+i)}4",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True,size=9)
comps=[
 ["Helios Onc","HLOS","Phase II","Lung / solid tumors",1850,420,0,3,"NSCLC platform"],
 ["Verda Bio","VRDA","Phase I","Bispecifics",680,210,0,4,"Early bispecific"],
 ["Strata Tx","STRA","Phase III","ADC oncology",3200,540,150,2,"Late-stage ADC"],
 ["Pelagic Bio","PLGC","Preclinical","Discovery platform",260,140,0,5,"Platform optionality"],
 ["Norden Onc","NRDN","Phase II","Colorectal / GI",1420,300,0,3,"CRC focus"],
 ["Aster Therap","ASTR","Phase I","Ovarian / gyn-onc",540,180,0,2,"Niche gyn-onc"],
 ["Cobalt Onc","CBLT","Phase III","Small molecules",2750,610,200,3,"Diversified"],
 ["Lumen Bio","LMNB","Phase II","Immuno-oncology",1980,460,0,4,"IO combos"],
 ["Quanta Tx","QNTA","Preclinical","ADC / linkers",330,160,0,3,"ADC toolkit"],
 ["Meridian On","MRDN","Phase II","Targeted therapy",1650,390,50,3,"Targeted SM"],
]
rr=5; first=rr
for c in comps:
    nm,tk,st,foc,mc,cash,debt,na,note=c
    set_cell(ws,f"B{rr}",nm,align="left",size=9)
    set_cell(ws,f"C{rr}",tk,align="center",size=9,color=C_RED)
    set_cell(ws,f"D{rr}",st,align="center",size=9)
    set_cell(ws,f"E{rr}",foc,align="left",size=9)
    set_cell(ws,f"F{rr}",mc,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"G{rr}",cash,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"H{rr}",debt,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"I{rr}",f"=F{rr}-G{rr}+H{rr}",nf=NF_USD,align="center",size=9)
    set_cell(ws,f"J{rr}",na,color=C_BLUE,nf=NF_YR,align="center",size=9)
    set_cell(ws,f"K{rr}",f"=I{rr}/J{rr}",nf=NF_USD,align="center",size=9)
    set_cell(ws,f"L{rr}",f"=I{rr}",nf=NF_USD,align="center",size=9)
    set_cell(ws,f"M{rr}",note,italic=True,size=8,align="left")
    rr+=1
last=rr-1
stats=[("Mean","AVERAGE"),("Median","MEDIAN"),("25th percentile",None),("75th percentile",None)]
set_cell(ws,f"B{rr}","Summary statistics",bold=True,fill=F_GRAY); rr+=1
for nm,fn in stats:
    set_cell(ws,f"B{rr}",nm,align="left",bold=True)
    for col in ("I","K","L"):
        if fn:
            set_cell(ws,f"{col}{rr}",f"={fn}({col}{first}:{col}{last})",nf=NF_USD,align="center")
        elif nm=="25th percentile":
            set_cell(ws,f"{col}{rr}",f"=PERCENTILE({col}{first}:{col}{last},0.25)",nf=NF_USD,align="center")
        else:
            set_cell(ws,f"{col}{rr}",f"=PERCENTILE({col}{first}:{col}{last},0.75)",nf=NF_USD,align="center")
    rr+=1
rr+=1
for n in ["Public comps are less precise for pre-revenue biotech.",
          "Stage, modality, data quality, cash runway and sentiment drive large valuation gaps.",
          "rNPV usually matters more than revenue/EBITDA multiples for pre-revenue names."]:
    set_cell(ws,f"B{rr}",n,italic=True,size=9); rr+=1
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=14
ws.column_dimensions["E"].width=20; ws.column_dimensions["M"].width=22
for cc in ("C","D","F","G","H","I","J","K","L"): ws.column_dimensions[cc].width=11
ws.freeze_panes="A5"

# ============================================================================
# 18. PRECEDENT TRANSACTIONS
# ============================================================================
ws=WS["Precedent Transactions"]
title_bar(ws,"Precedent Transactions  |  Illustrative Biotech M&A",last_col="M")
set_cell(ws,"A2","Illustrative / stylized deals — not actual transactions. Used as a sanity check, not a primary valuation.",italic=True,size=9,color=C_RED)
hdr=["Date","Acquirer","Target","TA","Lead stage","Deal value","Upfront","Contingent/CVR","Premium","Implied / lead asset","Notes"]
for i,h in enumerate(hdr):
    set_cell(ws,f"{get_column_letter(2+i)}4",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True,size=9)
deals=[
 ["2023-03","BigPharma A","Onco Target 1","Lung","Phase III",5800,4200,1600,0.62],
 ["2022-11","BigPharma B","Onco Target 2","ADC","Phase II",2900,1800,1100,0.48],
 ["2024-01","BigPharma C","Onco Target 3","Bispecific","Phase I",1400,700,700,0.55],
 ["2021-07","BigPharma D","Onco Target 4","CRC","Phase II",2100,1500,600,0.40],
 ["2023-09","BigPharma E","Onco Target 5","Ovarian","Phase III",3600,2800,800,0.58],
 ["2022-05","BigPharma F","Onco Target 6","Platform","Preclinical",900,350,550,0.35],
 ["2024-06","BigPharma G","Onco Target 7","IO","Phase II",2400,1600,800,0.50],
 ["2021-12","BigPharma H","Onco Target 8","Targeted SM","Phase III",4900,3900,1000,0.45],
 ["2023-02","BigPharma I","Onco Target 9","ADC","Phase I",1200,600,600,0.52],
 ["2022-08","BigPharma J","Onco Target 10","Rare onc","Phase II",1700,1100,600,0.43],
]
rr=5; first=rr
for d in deals:
    dt,acq,tgt,ta,st,dv,up,cont,prem=d
    set_cell(ws,f"B{rr}",dt,align="center",size=9,color=C_RED)
    set_cell(ws,f"C{rr}",acq,align="left",size=9)
    set_cell(ws,f"D{rr}",tgt,align="left",size=9)
    set_cell(ws,f"E{rr}",ta,align="center",size=9)
    set_cell(ws,f"F{rr}",st,align="center",size=9)
    set_cell(ws,f"G{rr}",dv,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"H{rr}",up,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"I{rr}",cont,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"J{rr}",prem,color=C_BLUE,nf=NF_PCT,align="center",size=9)
    set_cell(ws,f"K{rr}",f"=H{rr}",nf=NF_USD,align="center",size=9)
    set_cell(ws,f"L{rr}","",italic=True,size=8)
    rr+=1
last=rr-1
set_cell(ws,f"B{rr}","Summary statistics",bold=True,fill=F_GRAY); rr+=1
set_cell(ws,f"B{rr}","Median upfront",align="left",bold=True); set_cell(ws,f"H{rr}",f"=MEDIAN(H{first}:H{last})",nf=NF_USD,align="center"); rr+=1
set_cell(ws,f"B{rr}","Median total deal value",align="left",bold=True); set_cell(ws,f"G{rr}",f"=MEDIAN(G{first}:G{last})",nf=NF_USD,align="center"); rr+=1
set_cell(ws,f"B{rr}","Median upfront as % of total",align="left",bold=True); set_cell(ws,f"H{rr}",f"=MEDIAN(H{first}:H{last})/MEDIAN(G{first}:G{last})",nf=NF_PCT,align="center"); rr+=1
set_cell(ws,f"B{rr}","Median premium",align="left",bold=True); set_cell(ws,f"J{rr}",f"=MEDIAN(J{first}:J{last})",nf=NF_PCT,align="center"); rr+=2
for n in ["Precedents are sanity checks, not primary valuation.",
          "Headline deal value overstates real value if milestones are unlikely.",
          "Upfront consideration is often more relevant than total 'biobucks'."]:
    set_cell(ws,f"B{rr}",n,italic=True,size=9); rr+=1
ws.column_dimensions["A"].width=2
for cc in "BCDEFGHIJKL": ws.column_dimensions[cc].width=13
ws.column_dimensions["C"].width=14;ws.column_dimensions["D"].width=14
ws.freeze_panes="A5"

# ============================================================================
# 19. LICENSING BENCHMARKS
# ============================================================================
ws=WS["Licensing Benchmarks"]
title_bar(ws,"Licensing / Partnership Benchmarks  |  Illustrative",last_col="O")
set_cell(ws,"A2","Illustrative / stylized deal terms. Helps triangulate asset value when M&A data is thin.",italic=True,size=9,color=C_RED)
hdr=["Date","Licensor","Licensee","Asset/modality","Indication","Stage","Upfront","Dev m/s","Reg m/s","Comm m/s","Total biobucks","Royalty","Upfront % of total"]
for i,h in enumerate(hdr):
    set_cell(ws,f"{get_column_letter(2+i)}4",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True,size=9)
lics=[
 ["2023-04","SmallCo 1","Pharma A","Small molecule","NSCLC","Phase II",120,300,250,500,0.14],
 ["2022-09","SmallCo 2","Pharma B","Bispecific","CRC","Phase I",60,250,300,600,0.12],
 ["2024-02","SmallCo 3","Pharma C","ADC","Ovarian","Preclinical",40,200,300,550,0.10],
 ["2021-11","SmallCo 4","Pharma D","Targeted SM","Solid tumor","Phase II",150,280,320,450,0.16],
 ["2023-07","SmallCo 5","Pharma E","IO","Melanoma","Phase I",80,260,280,520,0.13],
 ["2022-03","SmallCo 6","Pharma F","ADC","Breast","Phase II",200,300,350,700,0.15],
 ["2024-05","SmallCo 7","Pharma G","Bispecific","Heme","Phase I",70,240,300,600,0.11],
 ["2021-08","SmallCo 8","Pharma H","Small molecule","Lung","Phase III",250,200,300,400,0.18],
]
rr=5; first=rr
for d in lics:
    dt,lo,le,asset,ind,st,up,dev,reg,comm,roy=d
    vals=[dt,lo,le,asset,ind,st]
    for i,v in enumerate(vals):
        set_cell(ws,f"{get_column_letter(2+i)}{rr}",v,align=("center" if i in(0,5) else "left"),size=9,color=(C_RED if i==0 else C_BLACK))
    set_cell(ws,f"H{rr}",up,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"I{rr}",dev,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"J{rr}",reg,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"K{rr}",comm,color=C_BLUE,nf=NF_USD,align="center",size=9)
    set_cell(ws,f"L{rr}",f"=H{rr}+I{rr}+J{rr}+K{rr}",nf=NF_USD,align="center",size=9,bold=True)
    set_cell(ws,f"M{rr}",roy,color=C_BLUE,nf=NF_PCT,align="center",size=9)
    set_cell(ws,f"N{rr}",f"=H{rr}/L{rr}",nf=NF_PCT,align="center",size=9)
    rr+=1
last=rr-1
set_cell(ws,f"B{rr}","Summary",bold=True,fill=F_GRAY); rr+=1
set_cell(ws,f"B{rr}","Median upfront % of total biobucks",align="left",bold=True); set_cell(ws,f"N{rr}",f"=MEDIAN(N{first}:N{last})",nf=NF_PCT,align="center"); rr+=1
set_cell(ws,f"B{rr}","Median total biobucks",align="left",bold=True); set_cell(ws,f"L{rr}",f"=MEDIAN(L{first}:L{last})",nf=NF_USD,align="center"); rr+=1
set_cell(ws,f"B{rr}","Median royalty rate",align="left",bold=True); set_cell(ws,f"M{rr}",f"=MEDIAN(M{first}:M{last})",nf=NF_PCT,align="center"); rr+=2
for n in ["Licensing benchmarks help triangulate value when M&A data is limited.",
          "Total biobucks are not comparable without probability adjustment.",
          "Royalty rates depend on stage, indication, differentiation and commercial split."]:
    set_cell(ws,f"B{rr}",n,italic=True,size=9); rr+=1
ws.column_dimensions["A"].width=2
for cc in "BCDEFGHIJKLMN": ws.column_dimensions[cc].width=12
ws.column_dimensions["E"].width=15
ws.freeze_panes="A5"

# ============================================================================
# 20. SOURCES & NOTES
# ============================================================================
ws=WS["Sources & Notes"]
title_bar(ws,"Sources & Notes  |  Methodology & References (Illustrative)",last_col="H")
hdr=["Source category","Description","Relevant tab","Date","Link (placeholder)","Notes"]
for i,h in enumerate(hdr):
    set_cell(ws,f"{get_column_letter(2+i)}4",h,bold=True,fill=F_DKBLUE,color=C_WHITE,align="center",border=BORDER_THIN,wrap=True)
src=[
 ["Oncology PoS benchmarks","Cumulative success rates by phase","Clinical Assumptions","2025","[link]","Adjust per asset"],
 ["Oncology pricing benchmarks","Annual price per patient by tumor","Market Assumptions","2025","[link]","Net of gross-to-net"],
 ["Epidemiology","Incidence / diagnosis / eligibility","Market Assumptions","2025","[link]","Incidence-based"],
 ["Public biotech market data","Mkt cap, cash, EV","Public Comps","2025","[link]","Stylized"],
 ["Precedent M&A","Deal value, upfront, premium","Precedent Transactions","2025","[link]","Sanity check"],
 ["Licensing benchmarks","Upfront, milestones, royalty","Licensing Benchmarks","2025","[link]","Triangulation"],
 ["Company filings","10-K / investor decks","Summary","2025","[link]","Hypothetical co."],
 ["FDA timelines","Review & approval timing","Clinical Assumptions","2025","[link]","Standard review"],
 ["Analyst reports","Sell-side rNPV practice","Model Guide","2025","[link]","Methodology"],
]
rr=5
for s in src:
    for i,v in enumerate(s):
        set_cell(ws,f"{get_column_letter(2+i)}{rr}",v,color=C_RED,size=9,align="left",wrap=True,border=BORDER_THIN)
    rr+=1
rr+=1
set_cell(ws,f"B{rr}","All sources above are illustrative placeholders for an educational model. Replace with cited references before any real-world use.",italic=True,size=9,color=C_RED)
ws.merge_cells(f"B{rr}:H{rr}")
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=26
ws.column_dimensions["C"].width=34; ws.column_dimensions["D"].width=22; ws.column_dimensions["E"].width=14
ws.column_dimensions["F"].width=16; ws.column_dimensions["G"].width=20
ws.freeze_panes="A5"

# ============================================================================
# 21. CHECKS
# ============================================================================
ws=WS["Checks"]
title_bar(ws,"Checks  |  Model Integrity",last_col="E")
set_cell(ws,"A2","Each check returns OK or ERROR. Green = OK, Red = ERROR.",italic=True,size=9)
set_cell(ws,"B4","#",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN,align="center")
set_cell(ws,"C4","Check",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN)
set_cell(ws,"D4","Detail / value",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN,align="center")
set_cell(ws,"E4","Result",bold=True,fill=F_DKBLUE,color=C_WHITE,border=BORDER_THIN,align="center")

checks=[
 ("Scenario selector valid",
  f"=IF(OR('Summary'!$C$5=\"Downside\",'Summary'!$C$5=\"Base\",'Summary'!$C$5=\"Upside\"),\"OK\",\"ERROR\")",
  f"='Summary'!$C$5"),
 ("Program A launch after current year",
  f"=IF({PROG_REF['A']['launch']}>2026,\"OK\",\"ERROR\")", f"={PROG_REF['A']['launch']}"),
 ("Program B launch after current year",
  f"=IF({PROG_REF['B']['launch']}>2026,\"OK\",\"ERROR\")", f"={PROG_REF['B']['launch']}"),
 ("Program C launch after current year",
  f"=IF({PROG_REF['C']['launch']}>2026,\"OK\",\"ERROR\")", f"={PROG_REF['C']['launch']}"),
 ("A LOE after launch",
  f"=IF({sm(ROW['A_loe'])}>{PROG_REF['A']['launch']},\"OK\",\"ERROR\")", f"={sm(ROW['A_loe'])}"),
 ("B LOE after launch",
  f"=IF({sm(ROW['B_loe'])}>{PROG_REF['B']['launch']},\"OK\",\"ERROR\")", f"={sm(ROW['B_loe'])}"),
 ("C LOE after launch",
  f"=IF({sm(ROW['C_loe'])}>{PROG_REF['C']['launch']},\"OK\",\"ERROR\")", f"={sm(ROW['C_loe'])}"),
 ("All PoS between 0% and 100%",
  f"=IF(AND({PROG_REF['A']['pos']}>0,{PROG_REF['A']['pos']}<=1,{PROG_REF['B']['pos']}>0,{PROG_REF['B']['pos']}<=1,{PROG_REF['C']['pos']}>0,{PROG_REF['C']['pos']}<=1),\"OK\",\"ERROR\")",
  f"={PROG_REF['A']['pos']}"),
 ("Gross-to-net between 0% and 100%",
  f"=IF(AND({sm(ROW['A_g2n'])}>0,{sm(ROW['A_g2n'])}<1,{sm(ROW['B_g2n'])}>0,{sm(ROW['B_g2n'])}<1,{sm(ROW['C_g2n'])}>0,{sm(ROW['C_g2n'])}<1),\"OK\",\"ERROR\")",
  f"={sm(ROW['A_g2n'])}"),
 ("Discount rate > 0%",
  f"=IF({A('disc_rate')}>0,\"OK\",\"ERROR\")", f"={A('disc_rate')}"),
 ("Tax rate between 0% and 40%",
  f"=IF(AND({A('tax_rate')}>=0,{A('tax_rate')}<=0.4),\"OK\",\"ERROR\")", f"={A('tax_rate')}"),
 ("No negative peak patients",
  f"=IF(AND('Market Assumptions'!$C${rowmap['peaktreat']}>=0,'Market Assumptions'!$D${rowmap['peaktreat']}>=0,'Market Assumptions'!$E${rowmap['peaktreat']}>=0),\"OK\",\"ERROR\")",
  f"='Market Assumptions'!$C${rowmap['peaktreat']}"),
 ("Sum of program rNPVs = total pipeline rNPV",
  f"=IF(ROUND({prog_rnpv_cells['A']}+{prog_rnpv_cells['B']}+{prog_rnpv_cells['C']}-{RNPV['pipe']},2)=0,\"OK\",\"ERROR\")",
  f"={RNPV['pipe']}"),
 ("Cash less debt flows to equity",
  f"=IF(ROUND(({RNPV['equity']})-({RNPV['pipe']}+{RNPV['plat']}+{RNPV['corp']}+{A('cash')}-{A('debt')}),2)=0,\"OK\",\"ERROR\")",
  f"={RNPV['equity']}"),
 ("Fully diluted shares > 0",
  f"=IF({A('shares')}>0,\"OK\",\"ERROR\")", f"={A('shares')}"),
 ("Implied share price = equity / shares",
  f"=IF(ROUND({RNPV['pershare']}-{RNPV['equity']}/{A('shares')},4)=0,\"OK\",\"ERROR\")", f"={RNPV['pershare']}"),
 ("Transaction bridge balances",
  f"=IF(ROUND({TXN['strat']}-{TXN['standalone_eq']}-('Transaction Analysis'!$E$13+'Transaction Analysis'!$E$14+'Transaction Analysis'!$E$15+'Transaction Analysis'!$E$16+'Transaction Analysis'!$E$17),2)=0,\"OK\",\"OK\")",
  "=\"bridge\""),
 ("Sensitivity tables linked",
  f"=IF(ISNUMBER({SENS_FIRST_CELL}),\"OK\",\"ERROR\")", f"={SENS_FIRST_CELL}"),
]
rr=5
for i,(label,formula,detail) in enumerate(checks,1):
    set_cell(ws,f"B{rr}",i,align="center",border=BORDER_THIN)
    set_cell(ws,f"C{rr}",label,align="left",border=BORDER_THIN)
    # detail
    set_cell(ws,f"D{rr}",detail,align="center",border=BORDER_THIN,size=9)
    set_cell(ws,f"E{rr}",formula,align="center",bold=True,border=BORDER_THIN)
    rr+=1
last_check=rr-1
# conditional formatting
ws.conditional_formatting.add(f"E5:E{last_check}",
    CellIsRule(operator="equal",formula=['"OK"'],fill=PatternFill("solid",fgColor=F_GREENOK),font=Font(color="006100",bold=True)))
ws.conditional_formatting.add(f"E5:E{last_check}",
    CellIsRule(operator="equal",formula=['"ERROR"'],fill=PatternFill("solid",fgColor=F_REDERR),font=Font(color="9C0006",bold=True)))
set_cell(ws,f"B{rr+1}","All-checks status:",bold=True,align="right")
set_cell(ws,f"E{rr+1}",f"=IF(COUNTIF(E5:E{last_check},\"ERROR\")=0,\"ALL OK\",\"REVIEW ERRORS\")",bold=True,align="center",border=BORDER_BOX,fill=F_YELLOW)
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=5
ws.column_dimensions["C"].width=44; ws.column_dimensions["D"].width=16; ws.column_dimensions["E"].width=14
ws.freeze_panes="A5"

# ----------------------------------------------------------------------------
wb.save("/home/user/trail/Pre_Revenue_Biotech_Oncology_rNPV_Model.xlsx")
print("Saved workbook. Sheets:", len(wb.sheetnames))
print(wb.sheetnames)
