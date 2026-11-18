# Reproducing data in "FGF22 deletion causes hidden hearing loss by affecting the function of inner hair cell ribbon synapses" with a random number generator

**Summary**

- 1,607 of the 2,184 typed numbers in two supplementary spreadsheets (`Table_1.XLSX`: ABR wave I amplitude and latency sheets; `Table_3.XLSX`: qPCR sheet) are equal to the four-decimal truncation of `a + b*z`, where `z` is MATLAB's default `randn` stream (`rng('default')`, Mersenne Twister seed 5489). That is 71 of 94 columns.
- Each column is a window of 24 consecutive draws (12 for qPCR). 64 of the 71 use `a` and `b` with at most two decimals (for example `1.7 + 0.4*z`). All windows start at stream position 5 + 12k, up to position 21,316.
- The paper presents the sheets as measured data: ABR amplitudes, latencies and qPCR results from mice. It does not say that any value was generated.
- Supporting observations: 16 more columns follow windows of the same stream to about 1e-3 without matching at the printed precision; the sheets hold 24 values per column where the Methods give n = 12 mice; Figure 1's significance stars equal the workbook's uncorrected paired t-tests.

## Paper

Shule Hou, Jifang Zhang, Yan Wu, Chen Junmin, Huang Yuyu, Baihui He, Yan Yang, Yuren Hong, Jiarui Chen, Jun Yang, Shuna Li. "FGF22 deletion causes hidden hearing loss by affecting the function of inner hair cell ribbon synapses". *Frontiers in Molecular Neuroscience* 15:922665 (2022). DOI: [10.3389/fnmol.2022.922665](https://doi.org/10.3389/fnmol.2022.922665). Europe PMC: [PMC9366910](https://europepmc.org/article/PMC/PMC9366910).

## Table or Dataset

`Table_1.XLSX` has sheets `AMP wave 8K`, `AMP wave 16K`, `Latency wave 8K`, `Latency wave 16K` (24 typed samples, rows 6-29, in each of 22 columns: a `-` and a `+` column at each of 11 levels, 90 to 40 dB SPL) and `ABR` (14 columns by frequency). Its Mean, SEM, SD and P-value rows are Excel formulas (`AVERAGE`, `STDEV`, `TTEST(...,2,1)`). `Table_3.XLSX` (`PCR结果`, transposed copy in `Sheet1`) holds 12 values for each of six groups and a one-way ANOVA per gene. The article text does not refer to these files by number; Figure 1 shows the corresponding means (item 9).

What the paper says (Methods, Auditory brainstem response testing): "Mice (n = 12) were weighed and anesthetized with intraperitoneal injections of 150 mg/kg ketamine and 6 mg/kg xylazine." and "Additionally, the ABR wave I amplitudes and peak latencies were identified manually (Song et al., 2006)." Figure 1 legend: "(A) Mean amplitudes of the ABR wave I in the Fgf22+/+ and Fgf22–/– groups at 8 and 16 kHz." Quantitative real-time PCR: "Freshly separated inner ears were collected from 6-week-old Fgf22+/+ (n = 6) and Fgf22–/– (n = 6) mice." Statistical analysis: "Data in Figures 1, 5–7 were analyzed by one-way analysis of variance using Graphpad Prism 8." Data availability statement: "The raw data supporting the conclusions of this article will be made available by the authors, without undue reservation." None of the Methods, captions or data availability statement mentions simulated, random or generated values.

## Finding

```matlab
rng('default');                          % Mersenne Twister, seed 5489
z = randn(21317, 1);
% one column = 24 consecutive draws from 0-based stream position p, p = 5 + 12*k
x = floor(1e4 * (a + b * z(p+1 : p+24))) / 1e4;
% Latency wave 16K, column C ('-', 90 dB): p = 173, a = 1.6, b = 0.5  ->  C6:C29
```

- **Reproduced:** 71 columns, 1,607 cells (1,603 as `floor(a+b*z)`, 4 as `floor(|a+b*z|)` for a negative draw). Values are truncated, not rounded: generated minus published lies in [0, 1e-4) for all 1,603 floor cells, and rounding would change 796 of them.
- **Ranges:** latency `a` rises from 1.6 to 2.4 as the level falls and `b` is 0.2-0.8; `a`, `b` per column are in `compare.csv` and `checks.py` item 5. At most levels both columns share the same `a`, `b`.
- **Stream positions:** every window starts at 5 + 12k. Each sheet occupies a band (`AMP wave 8K` 269-2957, `AMP wave 16K` 3941-14429, `Latency wave 8K` 15557-19493, `Latency wave 16K` 173-197 and 19661-21293, qPCR 329-1361). Two windows serve two columns each.
- **Derived rows:** Mean, SEM, SD and P-value are formulas of the typed samples (item 2), not separate draws.
- The paper does not say the values were simulated.
- **Run:** `python replay.py` prints, as its last line:
  `1607 of 1607 claimed cells reproduced exactly at their printed precision`
  `octave --no-gui --quiet replay.m` prints the same line.

<!-- table:summary -->
| sheet | typed values | columns reproduced | cells reproduced | cells in a window that differ | near-miss columns | columns with no window |
|---|---|---|---|---|---|---|
| AMP wave 8K | 528 | 15 of 22 | 331 | 29 | 4 | 3 |
| AMP wave 16K | 528 | 10 of 22 | 226 | 14 | 12 | 0 |
| Latency wave 8K | 528 | 21 of 22 | 495 | 9 | 0 | 1 |
| Latency wave 16K | 528 | 22 of 22 | 522 | 6 | 0 | 0 |
| PCR结果 | 72 | 3 of 6 | 33 | 3 | 0 | 3 |
| **total** | 2184 | 71 of 94 | 1607 | 61 | 16 | 7 |
<!-- /table:summary -->

## Published vs generated values

Built from `compare.csv`; the generated value is shown truncated to four decimals as printed. First and last rows only; `compare.csv` has the 1,607 cells with the exact generated value, `a`, `b`, stream position and difference.

<!-- table:lat -->
<table>
<tr><th rowspan="2">Latency wave 16K, 90 dB SPL (a = 1.6, b = 0.5)</th><th colspan="2">'-' (column C)</th><th colspan="2">'+' (column D)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>sample1 (row 6)</td><td>1.7667</td><td>1.7667</td><td>1.8334</td><td>1.8334</td></tr>
<tr><td>sample2 (row 7)</td><td>1.7956</td><td>1.7956</td><td>1.4951</td><td>1.4951</td></tr>
<tr><td>sample3 (row 8)</td><td>1.8258</td><td>1.8258</td><td>1.9125</td><td>1.9125</td></tr>
<tr><td>sample4 (row 9)</td><td>1.5348</td><td>1.5348</td><td>1.6916</td><td>1.6916</td></tr>
<tr><td>sample5 (row 10)</td><td>1.6918</td><td>1.6918</td><td>1.0851</td><td>1.0851</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>sample23 (row 28)</td><td>2.0130</td><td>2.0130</td><td>1.4754</td><td>1.4754</td></tr>
<tr><td>sample24 (row 29)</td><td>2.3634</td><td>2.3634</td><td>1.0678</td><td>1.0678</td></tr>
</table>
<!-- /table:lat -->

<!-- table:amp -->
<table>
<tr><th rowspan="2">AMP wave 16K, 60 dB SPL (a = 1.8, b = 0.8)</th><th colspan="2">'-' (column O)</th><th colspan="2">'+' (column P)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>sample1 (row 6)</td><td>1.4735</td><td>1.4735</td><td>2.0020</td><td>2.0020</td></tr>
<tr><td>sample2 (row 7)</td><td>0.8620</td><td>0.8620</td><td>1.1537</td><td>1.1537</td></tr>
<tr><td>sample3 (row 8)</td><td>1.8380</td><td>1.8380</td><td>1.9764</td><td>1.9764</td></tr>
<tr><td>sample4 (row 9)</td><td>1.0025</td><td>1.0025</td><td>2.4455</td><td>2.4455</td></tr>
<tr><td>sample5 (row 10)</td><td>0.3249</td><td>0.3249</td><td>1.5430</td><td>1.5430</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>sample23 (row 28)</td><td>1.1131</td><td>1.1131</td><td>1.3019</td><td>1.3019</td></tr>
<tr><td>sample24 (row 29)</td><td>1.3191</td><td>1.3191</td><td>2.4436</td><td>2.4436</td></tr>
</table>
<!-- /table:amp -->

<!-- table:pcr -->
<table>
<tr><th rowspan="2">PCR sheet (Table_3.XLSX)</th><th colspan="2">group2 (column C; a = 3.35843, b = 0.31692)</th><th colspan="2">group6 (column G; a = 3.30748, b = 0.3067)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>data1 (row 3)</td><td>3.7214</td><td>3.7214</td><td>2.6143</td><td>2.6143</td></tr>
<tr><td>data2 (row 4)</td><td>3.1590</td><td>3.1590</td><td>3.1343</td><td>3.1343</td></tr>
<tr><td>data3 (row 5)</td><td>2.9769</td><td>2.9769</td><td>3.5839</td><td>3.5839</td></tr>
<tr><td>data4 (row 6)</td><td>3.2779</td><td>3.2779</td><td>3.4285</td><td>3.4285</td></tr>
<tr><td colspan="5">&hellip;</td></tr>
<tr><td>data11 (row 13)</td><td>3.4982</td><td>3.4982</td><td>3.2437</td><td>3.2437</td></tr>
<tr><td>data12 (row 14)</td><td>2.9153</td><td>2.9153</td><td>3.5825</td><td>3.5825</td></tr>
</table>
<!-- /table:pcr -->

## Supporting observations (`python checks.py`)

1. **Sample size.** Every Table_1 column has 24 samples against n = 12 mice in the Methods; the qPCR groups have 12 values against n = 6 per genotype.
2. **Formulas.** 357 cached Mean/SEM/SD/p values equal their formulas on the typed samples. The p-values are paired t-tests of `-` against `+`; the Methods name one-way ANOVA, the legend two-way ANOVA with Bonferroni.
3. **Table_3.** `Sheet1` is the transpose of `PCR结果`; the three cached one-way ANOVAs (F = 7.551, 109.790, 86.894) are recomputed exactly.
4. **Shared windows.** `AMP wave 8K` columns I (`-`, 75 dB) and R (`+`, 55 dB) are affine copies of one window (correlation 1.000000); `AMP wave 16K` columns Q and T hold 20 identical numbers.
5. **Parameters.** 64 of 71 columns use round `a`, `b`; 7 need 3-5 decimals (for example 5.37026, 0.63532).
6. **Genotype contrast.** At the 28 levels where both columns are reproduced with the same `a`, `b`, 3 have p < 0.05 (0.0143, 0.0165, 0.0206). All 7 levels with p < 1e-5 are ones where a column has no window, a near-miss window or different `a`, `b`.
7. **Cells inside the windows that differ (61).** 18 are within one unit of the last digit (including the five 5-decimal cells); 36 have the generated four decimals but differ by a whole number (+1: 13, -1: 10, -2: 8, +2: 4, +3: 1); 5 differ by a tenth; 2 other. See `not_reproduced.csv`.
8. **Near-miss columns (16).** 12 `AMP wave 16K` columns (90-65 dB) and 4 `AMP wave 8K` columns (45, 40 dB) follow a window (11 with correlation above 0.9999): 358 of 384 cells lie within 3e-3 of a line `a + b*z`, but residuals reach 2.4e-3, far above the printed step (`near_miss.csv`).
9. **Figure 1.** The stars in Figure 1A and B (read from the PDF) equal those of the workbook's uncorrected paired t-tests at every level. In the 8 kHz amplitude panel the FGF22-/- curve starts near 5.3, the workbook's `+` column (mean 5.35); in the 16 kHz panel it starts near 3.7, the `-` column (3.71). The Results say the amplitude "was significantly reduced compared to Fgf22 +/+ mice" at 8 and 16 kHz.
10. **ABR threshold sheet** (multiples of 5 dB). For 13 of 14 columns the best-correlated of 40,000 windows (r = 0.85-0.99) starts at 5 + 12k, between positions 22,469 and 29,141. Not claimed: at 5 dB resolution `a` and `b` are not determined.

## Not explained

- The 61 cells of item 7 and the 16 near-miss columns of item 8; the cause is unknown.
- 7 columns without a window in the first 40,000 draws, and 0 hits from `rngdetect screen`: `AMP wave 8K` C, E, F (`-` 90, `-` 85, `+` 85 dB), `Latency wave 8K` T (`+`, 50 dB), qPCR group1, group3, group4. In group5 only sheet rows 6-14 (`data4`-`data12`) are in a window.
- Why windows start at 5 + 12k, and why values are truncated.
- `Table_4.XLSX` and `Table_5.XLSX` (patch-clamp fits, many digits): the 7 contiguous runs of 8 or more values gave 0 hits in `rngdetect screen`. `Table_2.XLSX` holds images and a note that source data for Figure 2 "are not available at this time" (lockdown in Shanghai).

## Open checks

- Earlier versions (thesis, preprint) by the authors were not searched.
- Whether the raw ABR traces and qPCR data exist (the data availability statement promises them on request).
- Figure 7 against `Table_3.XLSX`; the error bars of Figure 1 (SD or SEM).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- MATLAB's `randn` is a ziggurat transform on the Mersenne Twister. `replay.py` rebuilds it from the raw 32-bit words of `RandomState(5489)` and agrees with a MATLAB export to about 6e-15 over 16,000 draws. In Octave, `zig_randn_from_state.m` does the same from `mt19937_seed5489_state.txt`; Octave's own `randn` is a different algorithm.
- Offsets are 0-based draws; `replay.m` adds 1. A cell counts as reproduced when `floor(1e4*(a+b*z))/1e4` equals the printed number to 1e-9. `window_search.py` found the windows without prior offsets.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 3941–3964 | — of 24 |
| F1B2 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 6293–6316 | — of 24 |
| F1B3 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 6389–6412 | — of 24 |
| F1B4 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 9413–9436 | — of 24 |
| F1B5 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 12845–12868 | — of 24 |
| F1B6 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13277–13300 | — of 24 |
| F1B7 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13853–13876 | — of 24 |
| F1B8 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 14429–14452 | — of 24 |
| F1B9 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 12821–12844 | — of 23 |
| F1B10 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13325–13346 | — of 22 |
| F1B11 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13301–13320 | — of 20 |
| F1B12 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 8117–8134 | — of 18 |
| F1B13 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7477–7492 | — of 16 |
| F1B14 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 14409–14422 | — of 14 |
| F1B15 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 7498–7510 | — of 13 |
| F1B16 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 10504–10516 | — of 13 |
| F1B17 | Table_1.XLSX [AMP wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 4595–4606 | — of 11 |
| F1B18 | Table_1.XLSX [AMP wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13888–13898 | — of 11 |
| F2B1 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2189–2212 | — of 24 |
| F2B2 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2141–2164 | — of 24 |
| F2B3 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1157–1180 | — of 24 |
| F2B4 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 293–316 | — of 24 |
| F2B5 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 269–292 | — of 24 |
| F2B6 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1925–1948 | — of 24 |
| F2B7 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1781–1804 | — of 24 |
| F2B8 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1757–1780 | — of 24 |
| F2B9 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1157–1180 | — of 24 |
| F2B10 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1541–1564 | — of 24 |
| F2B11 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1373–1396 | — of 24 |
| F2B12 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2957–2980 | — of 24 |
| F2B13 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2765–2788 | — of 24 |
| F2B14 | Table_1.XLSX [AMP wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1522–1539 | — of 18 |
| F2B15 | Table_1.XLSX [AMP wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 642–652 | — of 10 |
| F3B1 | Table_1.XLSX [Latency wave 16K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 173–196 | — of 24 |
| F3B2 | Table_1.XLSX [Latency wave 16K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 197–220 | — of 24 |
| F4B1 | Table_1.XLSX [Latency wave 8K], column '+' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15581–15603 | — of 23 |
| F4B2 | Table_1.XLSX [Latency wave 8K], column '-' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15566–15580 | — of 15 |
| F5B1 | Table_3.XLSX [PCR结果], column 'group2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 329–340 | — of 12 |
| F5B2 | Table_3.XLSX [PCR结果], column 'group6' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1361–1372 | — of 12 |
| F5B3 | Table_3.XLSX [PCR结果], column 'MEF2D' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1292–1300 | — of 9 |
| F6B1 | Table_3.XLSX [Sheet1], row 'group2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 329–340 | — of 12 |
| F6B2 | Table_3.XLSX [Sheet1], row 'group6' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1361–1372 | — of 12 |
| F6B3 | Table_3.XLSX [Sheet1], row 'MEF2D' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1292–1300 | — of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `published_values.csv` | every numeric cell of both workbooks, with sheet, cell, labels and kind |
| `replay.py` | NumPy replay of the 71 windows; writes `compare.csv`, `not_reproduced.csv`, `near_miss.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same replay in MATLAB / GNU Octave |
| `checks.py` | the supporting observations |
| `compare.csv`, `not_reproduced.csv`, `near_miss.csv` | written by `replay.py`: reproduced cells; cells inside the windows that differ; near-miss columns |
| `window_search.py`, `screen/` | how the windows were found; saved output, including `rngdetect screen` runs |
| `build_csv.py`, `readme_tables.py` | rebuild `published_values.csv` (needs `sources/`) and the README tables |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by the National Natural Science Foundation of China (81600799, 81873698, 82000977, and 82171135), Shanghai Sailing Program (20YF1428900), and Shanghai Natural Science Foundation (21ZR1452800)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
