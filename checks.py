"""Consistency checks on the supplementary spreadsheets Table_1.XLSX and Table_3.XLSX (published_values.csv)
that need little or no random-number generator, plus the one check of the randn re-implementation.

Run replay.py first (it writes compare.csv, not_reproduced.csv and near_miss.csv).  Prints numbered
observations; exits non-zero if a recorded expectation fails.   Needs numpy and scipy.
"""

import csv
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay  # noqa: E402  (BLOCKS, NEAR_MISS, matlab_randn)

rows = list(csv.DictReader(open(HERE / "published_values.csv", newline="", encoding="utf-8")))
good = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))
bad = list(csv.DictReader(open(HERE / "not_reproduced.csv", newline="", encoding="utf-8")))
failed = []


def expect(cond, what):
    if not cond:
        failed.append(what)
        print("   EXPECTATION FAILED:", what)


def col_letter(cell):
    return "".join(ch for ch in cell if ch.isalpha())


def row_no(cell):
    return int("".join(ch for ch in cell if ch.isdigit()))


T1 = ("AMP wave 8K", "AMP wave 16K", "Latency wave 8K", "Latency wave 16K")
samples = defaultdict(dict)                       # (sheet, column) -> {row: value}
cached = {}                                       # (sheet, cell) -> cached formula value
for r in rows:
    if r["file"] != "Table_1.XLSX":
        continue
    if r["kind"] == "sample" and row_no(r["cell"]) >= 6:
        samples[(r["sheet"], col_letter(r["cell"]))][row_no(r["cell"])] = float(r["value"])
    elif r["kind"] == "cached":
        cached[(r["sheet"], r["cell"])] = float(r["value"])

# ------------------------------------------------------------------ 1
print("1. Sample sizes against the Methods")
n_per = Counter(len(v) for v in samples.values())
print(f"   Table_1: {len(samples)} columns of typed values, samples per column: {dict(n_per)} (rows 6-29, 'sample1'-'sample24')")
print("   Methods, ABR testing: 'Mice (n = 12) were weighed and anesthetized ...'; Figure 3 / 4: 'n = 6 animals/genotype'; "
      "qPCR: 'Fgf22+/+ (n = 6) and Fgf22-/- (n = 6)'")
pcr = [r for r in rows if r["sheet"] == "PCR结果" and r["kind"] == "sample"]
print(f"   Table_3 'PCR': {len(pcr)} typed values = 6 groups x 12 data rows ('data1'-'data12') for 3 genes (2 groups each)")
expect(set(n_per) == {24}, "every Table_1 column has 24 samples")

# ------------------------------------------------------------------ 2
print("2. The cached summary rows of Table_1 equal AVERAGE / STDEV / paired TTEST of the typed samples")
worst = 0.0
ncmp = 0
pvals = defaultdict(list)
for sheet in T1 + ("ABR",):
    cols = sorted({c for (s, c) in cached if s == sheet and row_no(c) == 3} if False else
                  {col_letter(cell) for (s, cell) in cached if s == sheet})
    for c in cols:
        x = np.array([samples[(sheet, c)][k] for k in sorted(samples[(sheet, c)])]) if (sheet, c) in samples else None
        if x is None:
            continue
        for rowlab, val in (("3", x.mean()), ("4", x.std(ddof=1) / math.sqrt(len(x))), ("5", x.std(ddof=1))):
            if (sheet, f"{c}{rowlab}") in cached:
                worst = max(worst, abs(cached[(sheet, f"{c}{rowlab}")] - val))
                ncmp += 1
    cs = sorted({col_letter(cell) for (s, cell) in cached if s == sheet and row_no(cell) == 30},
                key=lambda t: (len(t), t))
    for c in cs:
        nxt = chr(ord(c) + 1)
        a = np.array([samples[(sheet, c)][k] for k in sorted(samples[(sheet, c)])])
        b = np.array([samples[(sheet, nxt)][k] for k in sorted(samples[(sheet, nxt)])])
        p = stats.ttest_rel(a, b).pvalue
        worst = max(worst, abs(cached[(sheet, f"{c}30")] - p))
        ncmp += 1
        pvals[sheet].append(cached[(sheet, f"{c}30")])
print(f"   {ncmp} cached values recomputed (mean, SEM, SD, paired t-test p of the '-' and '+' column), largest difference {worst:.1e}")
for sheet in T1 + ("ABR",):
    p = pvals[sheet]
    print(f"   {sheet}: paired-t p-values at {len(p)} levels, {sum(v < 0.05 for v in p)} below 0.05, {sum(v < 0.001 for v in p)} below 0.001")
print("   the workbook formula is =TTEST(C6:C29,D6:D29,2,1) (type 1 = paired, rows pair sample k of '-' with sample k of '+');"
      " the paper's Methods name one-way ANOVA (Prism) and the legends two-way ANOVA with Bonferroni")
expect(worst < 1e-9, "cached statistics match the typed samples")

# ------------------------------------------------------------------ 3
print("3. Table_3: Sheet1 is the transpose of 'PCR' sheet; the cached one-way ANOVAs")
a = {(r["row_label"], r["column_label"]): float(r["value"]) for r in rows if r["sheet"] == "PCR结果" and r["kind"] == "sample"}
b = {(r["column_label"], r["row_label"]): float(r["value"]) for r in rows if r["sheet"] == "Sheet1" and r["kind"] == "copy"}
print(f"   {len(a)} values in 'PCR', {len(b)} in Sheet1, identical after transposing: {a == b}")
expect(a == b, "Sheet1 equals the transposed PCR sheet")
groups = {g: np.array([a[(f"data{i}", g)] for i in range(1, 13)]) for g in [f"group{k}" for k in range(1, 7)]}
for gene, (g1, g2) in {"SNAP-25": ("group1", "group2"), "GIPC3": ("group3", "group4"), "MEF2D": ("group5", "group6")}.items():
    F, p = stats.f_oneway(groups[g1], groups[g2])
    cells = {"SNAP-25": ("E26", "F26"), "GIPC3": ("M26", "N26"), "MEF2D": ("U26", "V26")}[gene]
    cF = [float(r["value"]) for c_ in cells for r in rows if r["sheet"] == "PCR\u7ed3\u679c" and r["kind"] == "analysis" and r["cell"] == c_]
    print(f"   {gene}: means {groups[g1].mean():.4f} vs {groups[g2].mean():.4f}, F = {F:.3f}, p = {p:.2e}; cached F, p in the sheet: {cF[0]:.3f}, {cF[1]:.2e}")
    expect(abs(cF[0] - F) < 1e-9 and abs(cF[1] - p) < 1e-12, f"{gene} ANOVA recomputed")
print("   each group has 12 values; the Methods give n = 6 per genotype and 'The reactions were replicated three times'")

# ------------------------------------------------------------------ 4
print("4. Where the windows sit in the stream")
offs = [(b[4], b[0], b[1]) for b in replay.BLOCKS] + [(b[4], b[0], b[1]) for b in replay.NEAR_MISS]
bad_grid = [o for o in offs if (o[0] - 5) % 12 != 0]
print(f"   {len(offs)} windows (71 reproduced, {len(replay.NEAR_MISS)} near-miss); offset - 5 divisible by 12 for {len(offs) - len(bad_grid)} of {len(offs)}")
expect(not bad_grid, "every window starts at 5 + 12*k")
rng_by_sheet = defaultdict(list)
for o, sh, c in offs:
    rng_by_sheet[sh].append(o)
for sh, v in rng_by_sheet.items():
    print(f"   {sh}: windows at stream positions {min(v)}-{max(v)}")
share = defaultdict(list)
for sh, c, g, l, off, a_, b_, rule in replay.BLOCKS:
    share[(sh, off)].append(c)
print("   windows used by two columns:", {k: v for k, v in share.items() if len(v) > 1})
for (sh, c1, c2) in (("AMP wave 8K", "I", "R"),):
    x = np.array([samples[(sh, c1)][k] for k in sorted(samples[(sh, c1)])])
    y = np.array([samples[(sh, c2)][k] for k in sorted(samples[(sh, c2)])])
    print(f"   {sh} columns {c1} ('-', 75 dB) and {c2} ('+', 55 dB): correlation {np.corrcoef(x, y)[0, 1]:.6f}")
    expect(np.corrcoef(x, y)[0, 1] > 0.99999, "AMP 8K I and R are affine copies")
q, t = (samples[("AMP wave 16K", "Q")], samples[("AMP wave 16K", "T")])
same = [k for k in q if q[k] == t.get(k)]
print(f"   AMP wave 16K columns Q ('-', 55 dB) and T ('+', 50 dB): {len(same)} of 24 cells hold identical numbers (rows {same})")
expect(len(same) == 20, "20 identical cells in AMP 16K Q and T")

# ------------------------------------------------------------------ 5
print("5. The parameters a, b of the 71 reproduced columns")
def ndec(x):
    s = repr(float(x))
    return len(s.split(".")[1]) if "." in s and "e" not in s else 0
ab = [(b[5], b[6]) for b in replay.BLOCKS]
n_round = sum(ndec(a_) <= 2 and ndec(b_) <= 2 for a_, b_ in ab)
print(f"   {n_round} columns use a and b with at most two decimals (e.g. a = 1.7, b = 0.4), {len(ab) - n_round} use fitted values with 3-5 decimals")
by = defaultdict(set)
for sh, c, g, l, off, a_, b_, rule in replay.BLOCKS:
    by[(sh, l)].add((g, a_, b_))
for sh in T1:
    print("   " + sh + ": " + "; ".join(f"{l} dB: " + "/".join(f"{g}({a_},{b_})" for g, a_, b_ in sorted(v, reverse=True))
                                        for (s, l), v in sorted(by.items(), key=lambda t: -float(t[0][1] or 0)) if s == sh))

print("6. The genotype contrast by level: paired-t p of the workbook, and whether the '-' and '+' columns share a and b")
pn = {}
for sheet in T1:
    ps = [r for r in rows if r["file"] == "Table_1.XLSX" and r["sheet"] == sheet and r["kind"] == "cached" and row_no(r["cell"]) == 30]
    for r in ps:
        c = col_letter(r["cell"])
        lvl = next(x["level"] for x in rows if x["sheet"] == sheet and x["cell"] == f"{c}2" or (x["sheet"] == sheet and x["cell"] == f"{c}6"))
        pn[(sheet, lvl)] = float(r["value"])
for sheet in T1:
    out_ = []
    for (sh, lvl), p in sorted(pn.items(), key=lambda t: -float(t[0][1])):
        if sh != sheet:
            continue
        ab_ = {g: (a_, b_) for s_, c_, g, l_, off_, a_, b_, rule_ in replay.BLOCKS if s_ == sheet and l_ == lvl}
        nm_ = [g for s_, c_, g, l_, off_ in replay.NEAR_MISS if s_ == sheet and l_ == lvl]
        state = "same a,b" if len(ab_) == 2 and ab_["-"] == ab_["+"] else ("a,b differ" if len(ab_) == 2 else
                 ("near-miss in " + "".join(nm_) if nm_ else "one column only"))
        out_.append(f"{lvl} dB p={p:.3g} [{state}]")
    print("   " + sheet + ": " + "; ".join(out_))
same_p = [p for (sh, lvl), p in pn.items() if all(
    len({g: (a_, b_) for s_, c_, g, l_, off_, a_, b_, r_ in replay.BLOCKS if s_ == sh and l_ == lvl}) == 2 and
    len({(a_, b_) for s_, c_, g, l_, off_, a_, b_, r_ in replay.BLOCKS if s_ == sh and l_ == lvl}) == 1 for _ in [0])]
low = [(k, p) for k, p in pn.items() if p < 1e-5]
print(f"   {len(same_p)} levels have both columns reproduced with the same a, b: {sum(p < 0.05 for p in same_p)} of them have p < 0.05 "
      f"(p = {', '.join(f'{p:.3g}' for p in sorted(same_p) if p < 0.05)}); {len(low)} levels have p < 1e-5 and none of them is among the {len(same_p)}")
expect(all(p >= 1e-5 for p in same_p), "no same-a,b level has p < 1e-5")

# ------------------------------------------------------------------ 7
print("7. Truncation, not rounding")
d = np.array([float(r["generated"]) - float(r["published"]) for r in good if r["rule"] == "floor"])
print(f"   {len(d)} floor cells: generated - published lies in [{d.min():.2e}, {d.max():.2e}] (a step of 1e-4); mean {d.mean():.2e}")
rounded_diff = sum(abs(round(float(r["generated"]), 4) - float(r["published"])) > 1e-9 for r in good if r["rule"] == "floor")
print(f"   with round-to-nearest the same parameters would give a different printed value in {rounded_diff} of {len(d)} cells")
expect(d.min() > -1e-9 and d.max() < 1e-4 + 1e-9, "floor cells lie within one step")
dec = Counter()
for r in rows:
    if r["kind"] == "sample" and r["sheet"] in T1:
        s = r["value"]
        dec[len(s.split(".")[1]) if "." in s else 0] += 1
print(f"   decimals of the {sum(dec.values())} typed Table_1 values (trailing zeros are not stored): {dict(sorted(dec.items()))}")
five = [(r["sheet"], r["cell"], r["value"]) for r in rows if r["kind"] == "sample" and r["sheet"] in T1 and "." in r["value"] and len(r["value"].split(".")[1]) > 4]
print(f"   values with more than four decimals: {five}")

# ------------------------------------------------------------------ 8
print("8. Cells inside the windows that do not reproduce")
cat = Counter(r["category"] for r in bad)
print(f"   {len(bad)} cells: {dict(cat)}")
shift_int = [r for r in bad if "shifted by" in r["category"] and float(r["category"].split("by ")[1]) == int(float(r["category"].split("by ")[1]))]
print(f"   {len(shift_int)} of them differ from the generated value by a whole number (+-1, +-2, +3) with the four decimals equal")

# ------------------------------------------------------------------ 9
print("9. Near-miss columns (follow a window to about 1e-3, not at the printed precision)")
nm = list(csv.DictReader(open(HERE / "near_miss.csv", newline="", encoding="utf-8")))
tab = defaultdict(list)
for r in nm:
    tab[(r["sheet"], r["cell"].rstrip("0123456789"), r["genotype"], r["dB SPL"])].append(r)
for k, v in tab.items():
    close = [abs(float(r["diff"])) for r in v if r["within_3e_3"] == "1"]
    print(f"   {k[0]} {k[1]} ({k[2]}, {k[3]} dB): {len(close)}/24 cells within 3e-3 of the fitted line, largest {max(close):.1e}")

# ------------------------------------------------------------------ 10
print("10. Columns with no window in the first 40,000 draws, and the detector run on them")
for ln in open(HERE / "screen" / "window_search.txt", encoding="utf-8"):
    p = [s.strip() for s in ln.split("|")]
    if len(p) > 12 and ("no window" in ln or (p[12].startswith("near-miss") and int(p[6]) < 17)):
        print(f"   {p[0]} column {p[1]} ({p[2]}{', ' + p[3] + ' dB' if p[3] else ''}): best window has {p[6]} cells within 3e-3")
out = HERE / "screen" / "rngdetect_out"
if out.exists():
    for f in sorted(out.glob("*.json")):
        d_ = json.load(open(f))
        print(f"   rngdetect screen {Path(d_['file']).name}: {d_['n_sequences']} sequences, {len(d_.get('hits') or [])} hits")

# ------------------------------------------------------------------ 11
print("11. The ABR threshold sheet (integer dB, multiples of 5): best-correlated window on the 5 + 12k grid")
z = replay.matlab_randn(40000)
print(f"   first draws {z[0]:.4f} {z[1]:.4f} {z[2]:.4f} {z[3]:.4f} (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
expect(abs(z[0] - 0.5377) < 5e-5 and abs(z[2] + 2.2588) < 5e-5, "randn re-implementation matches MATLAB's documented first draws")
W = np.lib.stride_tricks.sliding_window_view(z, 24)
Wm = (W - W.mean(1, keepdims=True)) / W.std(1, keepdims=True)
grid = (np.arange(len(Wm)) % 12) == 5
abr = defaultdict(dict)
for r in rows:
    if r["sheet"] == "ABR" and r["kind"] == "sample":
        abr[col_letter(r["cell"])][row_no(r["cell"])] = float(r["value"])
res = []
for c, dct in sorted(abr.items()):
    x = np.array([dct[k] for k in sorted(dct)])
    cc = Wm @ ((x - x.mean()) / x.std()) / 24
    best_all = int(np.argmax(np.abs(cc)))
    res.append((c, best_all, float(cc[best_all]), best_all % 12 == 5))
    print(f"   ABR column {c}: best window of all 40,000 offsets at {best_all} (offset - 5 divisible by 12: {best_all % 12 == 5}), correlation {cc[best_all]:.3f}")
print(f"   {sum(r[3] for r in res)} of {len(res)} columns have their best window on the grid; "
      f"for reference the largest correlation of a random 24-vector with the 40,000 windows is about 0.75-0.8")
print("   not claimed: thresholds are multiples of 5 dB, so a and b are not pinned down")

# ------------------------------------------------------------------ 12
print("12. Figure 1 against the workbook (stars transcribed by eye from the PDF, page 6)")
FIG1_STARS = {"AMP wave 8K": {90: "***", 85: "***", 80: "***", 60: "**", 50: "*"},
              "AMP wave 16K": {90: "***", 85: "***", 80: "***", 75: "*", 70: "***", 50: "*"},
              "Latency wave 8K": {60: "*"}, "Latency wave 16K": {}}
for sheet, fig in FIG1_STARS.items():
    wb = {int(lvl): ("***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "") for (sh, lvl), p in pn.items() if sh == sheet}
    wb = {k: v for k, v in wb.items() if v}
    print(f"   {sheet}: stars in the figure {fig}; stars from the workbook's paired-t p {wb}")
    expect(fig == wb, f"Figure 1 stars of {sheet} equal the workbook's uncorrected paired-t p-values")
m = lambda sheet, c: np.mean([samples[(sheet, c)][k] for k in samples[(sheet, c)]])
print(f"   8 kHz amplitude, 90 dB: workbook means '-' {m('AMP wave 8K', 'C'):.2f} and '+' {m('AMP wave 8K', 'D'):.2f}; the figure's FGF22-/- curve starts at about 5.3 and FGF22+/+ at about 2.5, so '-' = FGF22+/+ here")
print(f"   16 kHz amplitude, 90 dB: workbook means '-' {m('AMP wave 16K', 'C'):.2f} and '+' {m('AMP wave 16K', 'D'):.2f}; the figure's FGF22-/- curve starts at about 3.7 and FGF22+/+ at about 8.5, so '-' = FGF22-/-")

print()
if failed:
    print(f"{len(failed)} expectation(s) failed")
    sys.exit(1)
print("all recorded expectations hold")
