"""Rebuilds the tables of README.md from compare.csv and published_values.csv (run replay.py first).
Every block between <!-- table:NAME --> and <!-- /table:NAME --> is replaced.   Usage: python readme_tables.py
"""
import csv
import math
import re
from collections import Counter
from pathlib import Path

import replay

HERE = Path(__file__).resolve().parent
good = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))
bad = list(csv.DictReader(open(HERE / "not_reproduced.csv", newline="", encoding="utf-8")))
by = {(r["sheet"], r["cell"]): r for r in good}


def printed(r):
    g = float(r["generated"])
    return f"{(math.floor(abs(g) * 1e4 + 1e-7) / 1e4):.4f}"


def pair_table(sheet, cols, row0, n, show, title, sub):
    """two-level header: one pair (published, generated) per column"""
    head1 = "".join(f'<th colspan="2">{t}</th>' for t in sub)
    head2 = "<th>published</th><th>generated</th>" * len(cols)
    out = [f"<table>", f"<tr><th rowspan=\"2\">{title}</th>{head1}</tr>", f"<tr>{head2}</tr>"]
    last = None
    for i in show:
        if last is not None and i != last + 1:
            out.append(f'<tr><td colspan="{1 + 2 * len(cols)}">&hellip;</td></tr>')
        last = i
        cells = ""
        for c in cols:
            r = by[(sheet, f"{c}{row0 + i}")]
            cells += f"<td>{float(r['published']):.4f}</td><td>{printed(r)}</td>"
        out.append(f"<tr><td>{'sample' + str(i + 1) if row0 == 6 else 'data' + str(i + 1)} (row {row0 + i})</td>{cells}</tr>")
    out.append("</table>")
    return "\n".join(out)


def block(name):
    if name == "lat":
        return pair_table("Latency wave 16K", ["C", "D"], 6, 24, [0, 1, 2, 3, 4, 22, 23],
                          "Latency wave 16K, 90 dB SPL (a = 1.6, b = 0.5)", ["'-' (column C)", "'+' (column D)"])
    if name == "amp":
        return pair_table("AMP wave 16K", ["O", "P"], 6, 24, [0, 1, 2, 3, 4, 22, 23],
                          "AMP wave 16K, 60 dB SPL (a = 1.8, b = 0.8)", ["'-' (column O)", "'+' (column P)"])
    if name == "pcr":
        return pair_table("PCR结果", ["C", "G"], 3, 12, [0, 1, 2, 3, 10, 11],
                          "PCR sheet (Table_3.XLSX)", ["group2 (column C; a = 3.35843, b = 0.31692)", "group6 (column G; a = 3.30748, b = 0.3067)"])
    if name == "summary":
        sheets = ["AMP wave 8K", "AMP wave 16K", "Latency wave 8K", "Latency wave 16K", "PCR结果"]
        pub = replay.load_published()
        g = Counter(r["sheet"] for r in good)
        b = Counter(r["sheet"] for r in bad)
        t = Counter(k[0] for k in pub)
        cols = Counter(x[0] for x in replay.BLOCKS)
        nm = Counter(x[0] for x in replay.NEAR_MISS)
        nsh = {"AMP wave 8K": 22, "AMP wave 16K": 22, "Latency wave 8K": 22, "Latency wave 16K": 22, "PCR结果": 6}
        rows = ["| sheet | typed values | columns reproduced | cells reproduced | cells in a window that differ | near-miss columns | columns with no window |",
                "|---|---|---|---|---|---|---|"]
        for s in sheets:
            rows.append(f"| {s} | {t[s]} | {cols[s]} of {nsh[s]} | {g[s]} | {b[s]} | {nm[s]} | {nsh[s] - cols[s] - nm[s]} |")
        rows.append(f"| **total** | {sum(t[s] for s in sheets)} | {sum(cols.values())} of {sum(nsh.values())} | {sum(g.values())} | {sum(b.values())} | {sum(nm.values())} | "
                    f"{sum(nsh.values()) - sum(cols.values()) - sum(nm.values())} |")
        return "\n".join(rows)
    raise KeyError(name)


text = (HERE / "README.md").read_text(encoding="utf-8")
for name in re.findall(r"<!-- table:(\w+) -->", text):
    text = re.sub(rf"(<!-- table:{name} -->).*?(<!-- /table:{name} -->)", lambda m: f"{m.group(1)}\n{block(name)}\n{m.group(2)}", text, flags=re.S)
(HERE / "README.md").write_text(text, encoding="utf-8")
print("tables rebuilt")
