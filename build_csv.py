"""Transcribes the numeric cells of the two supplementary workbooks (sources/Table_1.XLSX and
sources/Table_3.XLSX, from the article's supplementary material) into published_values.csv.
Needs openpyxl and the workbooks in sources/ (not committed).  Run: python build_csv.py

Columns: file, sheet, cell, row_label, column_label, level, kind, value
  Table_1: column_label is the genotype sign ('-' or '+', as in the sheet), level the dB SPL (or kHz) of the
           column group; row_label is sample1..sample24 (or Mean / SEM / SD / P-value).
  Table_3: column_label is group1..group6 ('PCR结果') or data1..data12 ('Sheet1'); row_label the other axis.
  kind = sample    a typed value
         cached    value cached in the workbook for a formula (=AVERAGE(...), =STDEV(...), =TTEST(...))
         analysis  cached ANOVA block in Table_3 'PCR结果'
         copy      Table_3 'Sheet1' (the same 72 numbers transposed)
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
rows = []
for fname in ("Table_1.XLSX", "Table_3.XLSX"):
    f = openpyxl.load_workbook(HERE / "sources" / fname)
    v = openpyxl.load_workbook(HERE / "sources" / fname, data_only=True)
    for ws in f:
        wv = v[ws.title]
        for row in ws.iter_rows():
            for c in row:
                val = wv[c.coordinate].value
                if c.value is None or not isinstance(val, (int, float)) or isinstance(val, bool):
                    continue
                if fname == "Table_1.XLSX":
                    level = wv.cell(2, c.column).value
                    if level is None:
                        level = wv.cell(2, c.column - 1).value
                    kind = "cached" if isinstance(c.value, str) else "sample"
                    if c.row == 2:
                        continue
                    rows.append([fname, ws.title, c.coordinate, wv.cell(c.row, 2).value,
                                 wv.cell(1, c.column).value, level, kind, repr(val)])
                elif ws.title == "PCR结果":
                    if 3 <= c.row <= 14 and c.column <= 7:
                        rows.append([fname, ws.title, c.coordinate, wv.cell(c.row, 1).value,
                                     wv.cell(2, c.column).value, "", "sample", repr(val)])
                    else:
                        rows.append([fname, ws.title, c.coordinate, wv.cell(c.row, 1).value, "", "", "analysis", repr(val)])
                else:
                    rows.append([fname, ws.title, c.coordinate, wv.cell(c.row, 2).value,
                                 wv.cell(1, c.column).value, "", "copy", repr(val)])
with open(HERE / "published_values.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["file", "sheet", "cell", "row_label", "column_label", "level", "kind", "value"])
    w.writerows(rows)
print(len(rows), "numeric cells written to published_values.csv")
