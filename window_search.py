"""Finds, for every column of the Table_1 sheets (AMP / Latency waves) and the Table_3 PCR sheet, the window of
MATLAB's randn stream (rng('default'), seed 5489) that the column follows, and the parameters a, b with which
the printed values equal floor(a + b*z) (or round(a + b*z)) at four decimals.
Method (no prior knowledge of the offsets):
  1. pairs of cells give (a, b) for every start offset of a 40,000-draw stream; the offset with the most cells within 3e-3 wins;
  2. the (a, b) are refined by least squares on the cells within 6e-5, giving the 'tight' inliers;
  3. the roundest (a, b) that reproduces the most tight inliers at the printed precision is reported.
Usage:  python window_search.py > screen/window_search.txt        (about 5 minutes, one thread)
"""
import csv
import itertools
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from openpyxl.utils import coordinate_to_tuple, get_column_letter

import replay

HERE = Path(__file__).resolve().parent
N = 40000
z = replay.matlab_randn(N)

cols = {}
for r in csv.DictReader(open(HERE / "published_values.csv", encoding="utf-8")):
    if r["kind"] != "sample" or r["sheet"] in ("ABR", "Sheet1"):
        continue
    row, c = coordinate_to_tuple(r["cell"])
    cols.setdefault((r["sheet"], c), {})[row] = (float(r["value"]), r["column_label"], r["level"])


def find_offset(x):
    n = len(x)
    W = sliding_window_view(z, n)
    best = (0, 0)
    for i, j in itertools.combinations(range(min(8, n)), 2):
        dz = W[:, i] - W[:, j]
        ok = np.abs(dz) > 0.4
        b = np.where(ok, (x[i] - x[j]) / np.where(ok, dz, 1), 0)
        a = x[i] - b * W[:, i]
        cnt = (np.abs(a[:, None] + b[:, None] * W - x[None, :]) < 3e-3).sum(1) * ok
        k = int(np.argmax(cnt))
        if cnt[k] > best[0]:
            best = (int(cnt[k]), k)
    return best


def refine(x, g):
    best = (0, None)
    for i, j in itertools.combinations(range(len(x)), 2):
        dz = g[i] - g[j]
        if abs(dz) < 0.8:
            continue
        b = (x[i] - x[j]) / dz
        a = x[i] - b * g[i]
        inl = np.abs(a + b * g - x) < 4e-4
        if inl.sum() < max(best[0], 6):
            continue
        for tol in (2e-4, 8e-5, 6e-5):
            idx = np.where(inl)[0]
            A = np.vstack([np.ones(len(idx)), g[idx]]).T
            a, b = np.linalg.lstsq(A, x[idx], rcond=None)[0]
            inl = np.abs(a + b * g - x) < tol
            if inl.sum() < 6:
                break
        if inl.sum() > best[0]:
            best = (int(inl.sum()), (a, b, inl.copy()))
    return best


def roundest(x, g, a0, b0, inl):
    """roundest (a, b) and rule maximising the number of cells equal to the printed value"""
    best = None
    for rule in ("floor", "round"):
        for d in range(0, 6):
            st = 10.0 ** -d
            shift = 5e-5 if rule == "floor" else 0.0
            for a in np.round(np.arange(-6, 7) * st + round(a0 + shift, d), d):
                for b in np.round(np.arange(-6, 7) * st + round(b0, d), d):
                    m = int(replay.matches(x, g, a, b, rule).sum())
                    key = (m, -d)
                    if best is None or key > best[0]:
                        best = (key, float(a), float(b), rule, d)
    return best


print("sheet | col | genotype | level | offset | (offset-5)/12 | loose cells | tight cells | a | b | rule | exact cells | class")
for (sh, c), dct in sorted(cols.items()):
    rows = sorted(dct)
    x = np.array([dct[r][0] for r in rows])
    n = len(x)
    cnt, off = find_offset(x)
    geno, lvl = dct[rows[0]][1], dct[rows[0]][2]
    L = get_column_letter(c)
    if cnt < n // 2 + 1:
        print(f"{sh} | {L} | {geno} | {lvl} | none | | {cnt} | | | | | | no window in the first {N} draws")
        continue
    g = z[off:off + n]
    tight, fit = refine(x, g)
    if tight < 9:
        a0, b0 = np.polyfit(g, x, 1)[::-1]
        print(f"{sh} | {L} | {geno} | {lvl} | {off} | {(off - 5) / 12:.1f} | {cnt} | {tight} | {a0:.4f} | {b0:.4f} | | 0 | near-miss (correlation {np.corrcoef(g, x)[0, 1]:.5f})")
        continue
    a0, b0, inl = fit
    (m, nd), a, b, rule, d = roundest(x, g, a0, b0, inl)
    print(f"{sh} | {L} | {geno} | {lvl} | {off} | {(off - 5) / 12:.1f} | {cnt} | {tight} | {a} | {b} | {rule} | {m} | exact" + ("" if m == n else f" (cells off: {[rows[i] for i in np.where(~replay.matches(x, g, a, b, rule))[0]]})"))
