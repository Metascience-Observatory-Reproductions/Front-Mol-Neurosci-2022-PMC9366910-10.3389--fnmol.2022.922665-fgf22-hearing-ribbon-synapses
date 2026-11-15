"""Regenerate values of the supplementary spreadsheets Table_1.XLSX (ABR wave I amplitude and latency sheets)
and Table_3.XLSX (qPCR sheet) of Hou et al., "FGF22 deletion causes hidden hearing loss by affecting the
function of inner hair cell ribbon synapses", Frontiers in Molecular Neuroscience 15:922665 (2022),
https://doi.org/10.3389/fnmol.2022.922665, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(N, 1) after rng('default') (Mersenne Twister seed 5489, MATLAB's
ziggurat transform for randn), is read in order.  Each published column (24 sample values in Table_1, 12 in
Table_3) is a window of 24 (12) consecutive draws, printed as the four-decimal floor (rarely the rounded value)
of a + b*z.  BLOCKS lists the windows: sheet, column, genotype label, dB SPL, offset of the first sample in the
stream (0-based), a, b and the rule.  Every window starts at 5 + 12*k.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs of the
Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those); it reproduces MATLAB's randn
to about 1e-14 (checks.py prints the first draws against the values MATLAB documents).  replay.m uses
MATLAB's own randn.

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv (every claimed cell), not_reproduced.csv (cells inside the windows that do not reproduce;
they are expected) and near_miss.csv (columns that follow a window to about 1e-3 but not at the printed
precision; not claimed).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "published_values.csv"


# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def matches(x, g, a, b, rule):
    """True where the printed value x equals the 4-decimal floor (or round) of a + b*g"""
    v = a + b * np.asarray(g)
    if rule == "floor":
        p = np.floor(v * 1e4 + 1e-7) / 1e4
    else:
        p = np.sign(v) * np.floor(np.abs(v) * 1e4 + 0.5) / 1e4
    return np.abs(p - np.asarray(x)) < 1e-9


def matches(x, g, a, b, rule):
    """True where the printed value x equals the four-decimal floor (or rounded value) of a + b*g"""
    v = a + b * np.asarray(g)
    if rule == "floor":
        p = np.floor(v * 1e4 + 1e-7) / 1e4
    else:
        p = np.sign(v) * np.floor(np.abs(v) * 1e4 + 0.5) / 1e4
    return np.abs(p - np.asarray(x)) < 1e-9


def loose_fit(x, g, tol=3e-3):
    """(a, b) of the line through most cells: every pair of cells proposes one, the one with the most
    cells within tol wins and is refined by least squares on those cells"""
    best = (0, 0.0, 0.0)
    n = len(x)
    for i in range(n):
        for j in range(i + 1, n):
            dz = g[i] - g[j]
            if abs(dz) < 0.4:
                continue
            b = (x[i] - x[j]) / dz
            a = x[i] - b * g[i]
            c = int((np.abs(a + b * g - x) < tol).sum())
            if c > best[0]:
                best = (c, a, b)
    idx = np.where(np.abs(best[1] + best[2] * g - x) < tol)[0]
    a, b = np.polynomial.polynomial.polyfit(g[idx], x[idx], 1)
    return a, b


# ---------------------------------------------------------------- the windows
# (sheet, column, genotype label, dB SPL, offset of the first sample in the stream, a, b, rule)
BLOCKS = [
    ('AMP wave 16K', 'O', '-', '60', 12821, 1.8, 0.8, 'floor'),
    ('AMP wave 16K', 'P', '+', '60', 12845, 1.8, 0.8, 'floor'),
    ('AMP wave 16K', 'Q', '-', '55', 13325, 1.4, 0.9, 'floor'),
    ('AMP wave 16K', 'R', '+', '55', 13277, 1.4, 0.9, 'floor'),
    ('AMP wave 16K', 'S', '-', '50', 13301, 1.4, 0.9, 'floor'),
    ('AMP wave 16K', 'T', '+', '50', 13325, 1.4, 0.9, 'floor'),
    ('AMP wave 16K', 'U', '-', '45', 13877, 1.1, 0.9, 'floor'),
    ('AMP wave 16K', 'V', '+', '45', 13853, 1.1, 0.9, 'floor'),
    ('AMP wave 16K', 'W', '-', '40', 14405, 1.0, 0.5, 'floor'),
    ('AMP wave 16K', 'X', '+', '40', 14429, 1.0, 0.5, 'floor'),
    ('AMP wave 8K', 'D', '+', '90', 2189, 5.37026, 0.63532, 'floor'),
    ('AMP wave 8K', 'G', '-', '80', 1517, 1.3423, 1.01153, 'floor'),
    ('AMP wave 8K', 'H', '+', '80', 2141, 3.17, 0.58, 'floor'),
    ('AMP wave 8K', 'I', '-', '75', 1157, 1.47, 0.5, 'floor'),
    ('AMP wave 8K', 'J', '+', '75', 629, 2.24, 0.92, 'floor'),
    ('AMP wave 8K', 'K', '-', '70', 293, 2.0, 0.44, 'floor'),
    ('AMP wave 8K', 'L', '+', '70', 269, 2.0, 0.44, 'floor'),
    ('AMP wave 8K', 'M', '-', '65', 1901, 1.7, 0.44, 'floor'),
    ('AMP wave 8K', 'N', '+', '65', 1925, 1.7, 0.44, 'floor'),
    ('AMP wave 8K', 'O', '-', '60', 1781, 1.69999, 0.43998, 'floor'),
    ('AMP wave 8K', 'P', '+', '60', 1757, 1.70001, 0.43999, 'floor'),
    ('AMP wave 8K', 'Q', '-', '55', 1493, 1.0, 0.23, 'floor'),
    ('AMP wave 8K', 'R', '+', '55', 1157, 1.0, 0.23, 'floor'),
    ('AMP wave 8K', 'S', '-', '50', 1541, 1.0, 0.23, 'floor'),
    ('AMP wave 8K', 'T', '+', '50', 1373, 1.0, 0.23, 'floor'),
    ('Latency wave 16K', 'C', '-', '90', 173, 1.6, 0.5, 'floor'),
    ('Latency wave 16K', 'D', '+', '90', 197, 1.6, 0.5, 'floor'),
    ('Latency wave 16K', 'E', '-', '85', 19661, 1.6, 0.4, 'floor'),
    ('Latency wave 16K', 'F', '+', '85', 19685, 1.6, 0.4, 'floor'),
    ('Latency wave 16K', 'G', '-', '80', 20285, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'H', '+', '80', 20261, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'I', '-', '75', 20621, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'J', '+', '75', 20477, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'K', '-', '70', 20693, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'L', '+', '70', 20549, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'M', '-', '65', 20669, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'N', '+', '65', 20405, 1.7, 0.4, 'floor'),
    ('Latency wave 16K', 'O', '-', '60', 20909, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'P', '+', '60', 20741, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'Q', '-', '55', 20765, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'R', '+', '55', 21029, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'S', '-', '50', 20957, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'T', '+', '50', 21293, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'U', '-', '45', 21197, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'V', '+', '45', 20837, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'W', '-', '40', 21173, 1.9, 0.4, 'floor'),
    ('Latency wave 16K', 'X', '+', '40', 21245, 1.9, 0.4, 'floor'),
    ('Latency wave 8K', 'C', '-', '90', 15557, 1.83, 0.8, 'floor'),
    ('Latency wave 8K', 'D', '+', '90', 15581, 1.83, 0.8, 'floor'),
    ('Latency wave 8K', 'E', '-', '85', 16181, 1.9, 0.8, 'floor'),
    ('Latency wave 8K', 'F', '+', '85', 16205, 1.9, 0.8, 'floor'),
    ('Latency wave 8K', 'G', '-', '80', 16925, 2.0, 0.5, 'floor'),
    ('Latency wave 8K', 'H', '+', '80', 16949, 2.0, 0.5, 'floor'),
    ('Latency wave 8K', 'I', '-', '75', 17741, 2.1, 0.2, 'floor'),
    ('Latency wave 8K', 'J', '+', '75', 17765, 2.1, 0.2, 'floor'),
    ('Latency wave 8K', 'K', '-', '70', 18269, 2.2, 0.3, 'floor'),
    ('Latency wave 8K', 'L', '+', '70', 18293, 2.2, 0.3, 'floor'),
    ('Latency wave 8K', 'M', '-', '65', 17885, 2.2, 0.3, 'floor'),
    ('Latency wave 8K', 'N', '+', '65', 17909, 2.2, 0.3, 'floor'),
    ('Latency wave 8K', 'O', '-', '60', 18533, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'P', '+', '60', 18509, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'Q', '-', '55', 18821, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'R', '+', '55', 18845, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'S', '-', '50', 18797, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'U', '-', '45', 19469, 2.4, 0.4, 'floor'),
    ('Latency wave 8K', 'V', '+', '45', 18461, 2.3, 0.4, 'floor'),
    ('Latency wave 8K', 'W', '-', '40', 19493, 2.4, 0.4, 'floor'),
    ('Latency wave 8K', 'X', '+', '40', 18989, 2.3, 0.4, 'floor'),
    ('PCR结果', 'C', 'group2', '', 329, 3.35843, 0.31692, 'floor'),
    ('PCR结果', 'F', 'group5', '', 1289, 4.5576, 0.3706, 'floor'),
    ('PCR结果', 'G', 'group6', '', 1361, 3.30748, 0.3067, 'floor'),
]

# columns that follow a window to about 1e-3 but not at the printed precision (sheet, column, genotype, dB SPL, offset); not claimed
NEAR_MISS = [
    ('AMP wave 16K', 'C', '-', '90', 3941),
    ('AMP wave 16K', 'D', '+', '90', 4589),
    ('AMP wave 16K', 'E', '-', '85', 6293),
    ('AMP wave 16K', 'F', '+', '85', 6389),
    ('AMP wave 16K', 'G', '-', '80', 7469),
    ('AMP wave 16K', 'H', '+', '80', 7493),
    ('AMP wave 16K', 'I', '-', '75', 8117),
    ('AMP wave 16K', 'J', '+', '75', 8501),
    ('AMP wave 16K', 'K', '-', '70', 9413),
    ('AMP wave 16K', 'L', '+', '70', 9869),
    ('AMP wave 16K', 'M', '-', '65', 10493),
    ('AMP wave 16K', 'N', '+', '65', 10469),
    ('AMP wave 8K', 'U', '-', '45', 2957),
    ('AMP wave 8K', 'V', '+', '45', 2885),
    ('AMP wave 8K', 'W', '-', '40', 2765),
    ('AMP wave 8K', 'X', '+', '40', 2789),
]

def printed(v, rule):
    """the four-decimal value that would be printed for the generated v"""
    if rule == "floor":
        return math.floor(v * 1e4 + 1e-7) / 1e4
    return math.copysign(math.floor(abs(v) * 1e4 + 0.5) / 1e4, v)


def classify(g, p, rule):
    """what a cell that differs from the generated value looks like"""
    pa = printed(abs(g), rule)
    k = p - pa
    m = round(k / 0.1)
    if abs(k) < 1.2e-4:
        return "within one unit of the last printed digit"
    if m != 0 and abs(k - 0.1 * m) < 1.2e-4:
        return f"fractional part equal, shifted by {m * 0.1:+.1f}"
    return "other"


def window(sheet):
    return (3, 12) if sheet.startswith("PCR") else (6, 24)      # first sample row, number of samples


def sci(d):
    return "0" if d == 0 else f"{d:.2e}"


def load_published():
    pub = {}
    for r in csv.DictReader(open(DATA, newline="", encoding="utf-8")):
        if r["kind"] == "sample" and r["sheet"] != "ABR":
            pub[(r["sheet"], r["cell"])] = float(r["value"])
    return pub


# Cells inside the windows that do not reproduce (sheet|cell); expected, listed in not_reproduced.csv.
EXPECTED_NOT_REPRODUCED = {
    'AMP wave 16K|Q12', 'AMP wave 16K|Q16', 'AMP wave 16K|Q19', 'AMP wave 16K|S26',
    'AMP wave 16K|S27', 'AMP wave 16K|S28', 'AMP wave 16K|T28', 'AMP wave 16K|U6',
    'AMP wave 16K|U12', 'AMP wave 16K|U16', 'AMP wave 16K|U28', 'AMP wave 16K|W9',
    'AMP wave 16K|W24', 'AMP wave 16K|W29', 'AMP wave 8K|D11', 'AMP wave 8K|G10',
    'AMP wave 8K|G29', 'AMP wave 8K|H23', 'AMP wave 8K|H29', 'AMP wave 8K|J13',
    'AMP wave 8K|J16', 'AMP wave 8K|J18', 'AMP wave 8K|J24', 'AMP wave 8K|K16',
    'AMP wave 8K|L22', 'AMP wave 8K|M6', 'AMP wave 8K|M8', 'AMP wave 8K|M15',
    'AMP wave 8K|M20', 'AMP wave 8K|O9', 'AMP wave 8K|O19', 'AMP wave 8K|O24',
    'AMP wave 8K|O27', 'AMP wave 8K|P13', 'AMP wave 8K|P15', 'AMP wave 8K|P18',
    'AMP wave 8K|P28', 'AMP wave 8K|Q9', 'AMP wave 8K|Q23', 'AMP wave 8K|Q28',
    'AMP wave 8K|R6', 'AMP wave 8K|R25', 'AMP wave 8K|R27', 'Latency wave 16K|E22',
    'Latency wave 16K|E25', 'Latency wave 16K|F12', 'Latency wave 16K|F13', 'Latency wave 16K|F29',
    'Latency wave 16K|N28', 'Latency wave 8K|C11', 'Latency wave 8K|C14', 'Latency wave 8K|D29',
    'Latency wave 8K|I18', 'Latency wave 8K|I26', 'Latency wave 8K|J26', 'Latency wave 8K|J27',
    'Latency wave 8K|J28', 'Latency wave 8K|M20', 'PCR结果|F3', 'PCR结果|F4',
    'PCR结果|F5',
}


def main():
    pub = load_published()
    top = max(off + window(sh)[1] for sh, _, _, _, off, _, _, _ in BLOCKS)
    top = max(top, max(off + window(sh)[1] for sh, _, _, _, off in NEAR_MISS))
    z = matlab_randn(top)

    fields = ["sheet", "cell", "row", "genotype", "dB SPL", "stream_position", "draw", "a", "b", "rule",
              "published", "generated", "diff"]
    good, bad = [], []
    for sheet, col, geno, lvl, off, a, b, rule in BLOCKS:
        row0, n = window(sheet)
        for i in range(n):
            cell = f"{col}{row0 + i}"
            if (sheet, cell) not in pub:
                continue
            p = pub[(sheet, cell)]
            g = a + b * float(z[off + i])
            if abs(printed(g, rule) - p) < 1e-9:
                used, cat = rule, ""
            elif g < 0 and abs(printed(abs(g), rule) - p) < 1e-9:
                used, cat = "abs", ""                          # a negative draw printed as its absolute value
            else:
                used = "none"
                cat = classify(g, p, rule)
            rec = dict(sheet=sheet, cell=cell, row=row0 + i, genotype=geno, **{"dB SPL": lvl},
                       stream_position=off + i, draw=repr(float(z[off + i])), a=repr(a), b=repr(b),
                       rule=used, published=repr(p), generated=repr(g), diff=sci(p - g))
            if used == "none":
                rec["category"] = cat
                bad.append(rec)
            else:
                good.append(rec)
    for name, rows, flds in (("compare.csv", good, fields), ("not_reproduced.csv", bad, fields + ["category"])):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, flds)
            w.writeheader()
            w.writerows(rows)

    # columns that follow a window to about 1e-3 but not at the printed precision (not claimed)
    nm_rows, nm_summary = [], []
    for sheet, col, geno, lvl, off in NEAR_MISS:
        row0, n = window(sheet)
        xs = np.array([pub[(sheet, f"{col}{row0 + i}")] for i in range(n)])
        g = z[off:off + n]
        a, b = loose_fit(xs, g)
        res = xs - (a + b * g)
        close = np.abs(res) < 3e-3
        nm_summary.append((sheet, col, int(close.sum()), float(np.abs(res[close]).max())))
        for i in range(n):
            nm_rows.append(dict(sheet=sheet, cell=f"{col}{row0 + i}", genotype=geno, **{"dB SPL": lvl},
                                stream_position=off + i, draw=repr(float(g[i])), a=repr(float(a)), b=repr(float(b)),
                                published=repr(float(xs[i])), fitted=repr(float(a + b * g[i])),
                                diff=sci(float(res[i])), within_3e_3=int(close[i])))
    with open(HERE / "near_miss.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["sheet", "cell", "genotype", "dB SPL", "stream_position", "draw", "a", "b",
                               "published", "fitted", "diff", "within_3e_3"])
        w.writeheader()
        w.writerows(nm_rows)

    found = {f"{r['sheet']}|{r['cell']}" for r in bad}
    n_floor = sum(r["rule"] == "floor" for r in good)
    n_abs = sum(r["rule"] == "abs" for r in good)
    print(f"{len(BLOCKS)} windows of one randn stream (0-based positions, every window starts at 5 + 12*k), up to position {top - 1}")
    print(f"{len(good)} cells reproduced: {n_floor} as the four-decimal floor of a + b*z, {n_abs} as the floor of |a + b*z| (negative draw)")
    print(f"{len(bad)} cells inside the windows do not reproduce (not_reproduced.csv)")
    print(f"{len(NEAR_MISS)} more columns follow a window to within 3e-3 for "
          f"{sum(s[2] for s in nm_summary)} of {sum(window(s[0])[1] for s in NEAR_MISS)} cells but not at printed precision "
          f"(near_miss.csv; not claimed)")
    if found != set(EXPECTED_NOT_REPRODUCED):
        print("unexpected difference in the non-reproduced set:", sorted(found - set(EXPECTED_NOT_REPRODUCED)),
              sorted(set(EXPECTED_NOT_REPRODUCED) - found))
        print(f"0 of {len(good)} claimed cells accepted")
        return 1
    print(f"{len(good)} of {len(good)} claimed cells reproduced exactly at their printed precision")
    return 0


if __name__ == "__main__":
    sys.exit(main())
