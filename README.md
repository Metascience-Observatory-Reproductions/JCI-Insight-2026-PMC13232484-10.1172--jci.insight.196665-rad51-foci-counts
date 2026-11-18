# Reproducing data in "AURKA inhibitor VIC-1911 induces mitotic defects and functional BRCAness, sensitizing prostate cancer to PARP inhibition" with a random number generator

**Summary**

- In the supplementary spreadsheet `jciinsight-11-196665-s297.xlsx`, sheet 'Figure 5G' ("RAD51 loci in C4-2B cells") holds 150 whole-number counts in each of four columns (Veh, VIC1911, Olaparib, Olaparib+VIC1911). 592 of its 600 cells equal the output of NumPy's `default_rng` normal draws, one seed per column (seeds 1, 2, 3, 4), floored and held to a per-column 0..max range.
- Two columns reproduce completely (Veh 150/150, Olaparib 150/150). VIC1911 reproduces in 148 cells and Olaparib+VIC1911 in 144; the 8 other cells are published as 0 where the recipe gives 1–7 (see "Not explained").
- The paper presents the columns as "the quantification of RAD51 nuclear foci per view field; 150 fields per treatment" from immunofluorescence on C4-2B cells, and uses them to conclude that VIC-1911 causes "functional BRCAness". It does not say they were simulated or generated.
- Applied to the other 99 seeds (0–99), the same recipes match 3–41 of 150 cells, against 144–150 for the matching seed (`controls.py`).

## Paper

Galina Gritsina, Sandip Kumar Rath, Hongshun Shi, Qi Chu, Wanqing Xie, Que Thanh Thanh Nguyen, Sambhavi Senthil, Thomas J. Myers, Mehmet A. Bilen, Sarah E. Fenton, Maha Hussain, David S. Yu, Jonathan C Zhao, Jindan Yu.
"AURKA inhibitor VIC-1911 induces mitotic defects and functional BRCAness, sensitizing prostate cancer to PARP inhibition."
*JCI Insight* 2026;11(9):e196665.
DOI: [10.1172/jci.insight.196665](https://doi.org/10.1172/jci.insight.196665) · [Europe PMC (PMC13232484)](https://europepmc.org/article/PMC/PMC13232484)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

The values are in the open-access supplementary file "Supporting data values" (`jciinsight-11-196665-s297.xlsx`), sheet 'Figure 5G'. Row 1 reads "RAD51 loci in C4-2B cells"; row 2 names the columns Veh, VIC1911, Olaparib, Olaparib+VIC1911; rows 3–152 hold the counts. The transcription is `JCI-Insight-2026-PMC13232484-10.1172--jci.insight.196665-rad51-foci-counts.csv` (with the sheet row of each line).

What the paper says they are:

- Figure 5 legend, panel F: "C4-2B cells were treated with either vehicle, olaparib (1 μM), VIC-1911 (0.1 μM), or both for 24 hours, fixed, and subjected to confocal imaging, which revealed an increased number of nuclear RAD51 foci in olaparib-treated cells, but not in cells treated with VIC-1911 or VIC-1911 and PARPi combination."
- Figure 5 legend, panel G: "Scatter plot shows the quantification of RAD51 nuclear foci per view field; 150 fields per treatment were evaluated."
- Results: "First, we found that olaparib alone induced a strong HR response in C4-2B cells, evident by a significant increase in nuclear RAD51 foci (Figure 5, F and G)" and "These results suggest that VIC-1911 leads to functional BRCAness in PCa cells."
- Data availability: "Raw data and calculations are available in the Supporting Data Values file and from the corresponding author upon request."
- Statistics (Methods): "One-way ANOVA followed by Dunnett’s multiple-comparison test was used to analyze data involving 4 independent groups."

The paper contains no sentence saying these counts were simulated, generated or illustrative (searched the Methods, legends and data availability for simulat-, random-, synthetic, seed, hypothetical, illustrat-, example). The word "randomized" appears only for mouse treatment arms.

## Finding

Recipe (Python; seed per column, 150 draws each, stream positions 0–149):

```python
import numpy as np
for col, (seed, mean, sd, top) in {"Veh": (1, 3.0, 1.66, 5), "VIC1911": (2, 3.0, 1.66, 5),
                                   "Olaparib": (3, 8.0, 5.0, 15), "Olaparib+VIC1911": (4, 4.0, 2.34, 7)}.items():
    x = np.random.default_rng(seed).normal(mean, sd, 150)   # mean + sd * standard normal
    count = np.clip(np.floor(x), 0, top)                    # whole numbers, held at 0 and at top
```

- **Values.** Each published cell is compared with the floored and clipped draw. Reproduced means identical, not approximately equal. `compare.csv` also gives the unrounded draw (`*_generated`) and published − generated (`*_diff`).
- **Ranges and distribution.** Each column looks like a normal distribution cut off at 0 and at a maximum: 15, 15, 13 and 21 cells at 0, and 9, 14, 15 and 14 cells at the column maximum (5, 5, 15, 7). Pile-ups at both ends are what clipping produces.
- **Parameters.** The mean, SD and maximum of each column were found by a grid search against the published column (the search script is not part of this repository), not read from the paper; the replay and `controls.py` use the values found, so they can be checked but not re-derived from here. The VIC1911 column came out with the same mean and SD as Veh (3 and 1.66), which was not imposed. Veh's recipe is the same as `round(2.5 + 1.66 z)` clipped to 0..5.
- **Stream positions.** All four columns use stream positions 0–149 of their own seed with no gaps.
- **No derived columns.** The four columns are counts, not sums or ratios of one another.
- The paper does not say the values were simulated.

Run `python replay.py`; it prints:

```
592 of 592 claimed cells reproduced (8 further cells are not reproduced; see "Not explained" in README.md)
```

## Published vs generated values

"published" is the cell in the spreadsheet; "generated" is `clip(floor(draw), 0, top)`. Bold cells are the 8 that differ. All 150 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Veh</th><th colspan="2">VIC1911</th><th colspan="2">Olaparib</th><th colspan="2">Olaparib+VIC1911</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>3</td><td>3</td><td>3</td><td>3</td><td>15</td><td>15</td><td>2</td><td>2</td></tr>
<tr><td>4</td><td>4</td><td>4</td><td>2</td><td>2</td><td>0</td><td>0</td><td>3</td><td>3</td></tr>
<tr><td>5</td><td>3</td><td>3</td><td>2</td><td>2</td><td>10</td><td>10</td><td>7</td><td>7</td></tr>
<tr><td>6</td><td>0</td><td>0</td><td>0</td><td>0</td><td>5</td><td>5</td><td>5</td><td>5</td></tr>
<tr><td>7</td><td>4</td><td>4</td><td>5</td><td>5</td><td>5</td><td>5</td><td>0</td><td>0</td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>38</td><td>4</td><td>4</td><td>3</td><td>3</td><td>11</td><td>11</td><td><b>0</b></td><td><b>6</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>43</td><td>0</td><td>0</td><td>3</td><td>3</td><td>9</td><td>9</td><td><b>0</b></td><td><b>5</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>51</td><td>3</td><td>3</td><td>0</td><td>0</td><td>8</td><td>8</td><td><b>0</b></td><td><b>7</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>72</td><td>3</td><td>3</td><td>3</td><td>3</td><td>5</td><td>5</td><td><b>0</b></td><td><b>1</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>78</td><td>4</td><td>4</td><td>0</td><td>0</td><td>2</td><td>2</td><td><b>0</b></td><td><b>6</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>91</td><td>3</td><td>3</td><td><b>0</b></td><td><b>4</b></td><td>14</td><td>14</td><td>0</td><td>0</td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>100</td><td>3</td><td>3</td><td>1</td><td>1</td><td>14</td><td>14</td><td><b>0</b></td><td><b>6</b></td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>120</td><td>3</td><td>3</td><td><b>0</b></td><td><b>5</b></td><td>13</td><td>13</td><td>1</td><td>1</td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>150</td><td>3</td><td>3</td><td>5</td><td>5</td><td>10</td><td>10</td><td>3</td><td>3</td></tr>
<tr><td>151</td><td>3</td><td>3</td><td>2</td><td>2</td><td>12</td><td>12</td><td>3</td><td>3</td></tr>
<tr><td>152</td><td>1</td><td>1</td><td>4</td><td>4</td><td>8</td><td>8</td><td>5</td><td>5</td></tr>
</table>

## Supporting observations (`python checks.py`, `python controls.py`)

1. **Layout.** 150 rows in each column, matching "150 fields per treatment"; every cell a whole number.
2. **Bounds.** Minimum 0 in each column; maxima 5, 5, 15, 7. Counts at the maximum: 9, 14, 15, 14. Counts one below the maximum: 22, 27, 3, 13. Olaparib has 15 cells at 15 and 3 at 14.
3. **Summaries.** Means 2.400, 2.447, 7.560, 3.320; SDs 1.351, 1.473, 4.483, 2.144. One-way ANOVA F = 126.11, p = 3.0e-63. Dunnett vs Veh: VIC1911 p = 0.998, Olaparib p < 1e-15, Olaparib+VIC1911 p = 0.0086. This agrees in direction with the text (olaparib raises foci, VIC-1911 alone does not); the figure's significance stars are not in the spreadsheet, so exact agreement was not checked.
4. **Independence.** The largest correlation between two columns is 0.129 (rows are fields, not pairs).
5. **Seed specificity (`controls.py`).** With the same recipe, seed 1 gives 150/150 cells for Veh; the other 99 seeds give 19–41. VIC1911: 148 vs 16–37; Olaparib: 150 vs 3–17; Olaparib+VIC1911: 144 vs 10–32.
6. **Sibling sheet.** Sheet 'Figure S5D' ("RAD51 loci in PC3 cells") has the same layout (150 × 4 whole numbers, header Veh, VIC1911, Olaparib, Olaparib+VIC1911). The four recipes above applied to seeds 0–99 match at most 41, 44, 20 and 27 of 150 cells (`controls.py`); no column equals a Figure 5G column.

## Not explained

- **8 cells in 'Figure 5G'.** VIC1911 rows 91 and 120, and Olaparib+VIC1911 rows 38, 43, 51, 72, 78 and 100 are published as 0, where the recipe gives 4, 5, 6, 5, 7, 1, 6 and 6. All eight are zeros; nothing in the spreadsheet explains them. Possible explanations include a further step applied to those two columns, edits after generation, or a recipe that differs slightly from the one found here. None of these was tested.
- **How the parameters and bounds arose.** Why the counts are held at 0 and at 5, 5, 15 and 7 is not explained.
- **Sheet 'Figure S5D'** (PC3 cells): not reproduced by these recipes or seeds (observation 6). `rngdetect screen` on the four columns (CPU, non-deep) found no match (`screen/figure_S5D/screen_plain_cpu.json`); the deep screen hit its 600 s limit with no hits and is incomplete (`screen/figure_S5D/screen_deep_cpu_timed_out.json`). Absence of a hit is not proof that no generator was used.
- **Other sheets.** The original screen tested 180 sequences across the workbook and filed only the four columns above (the screen's run record, `screen/findings.v2.json`). Other sheets (cell viability, tumour volumes, band intensities, DR-GFP percentages) were not matched by it; I did not test them further.
- **How the values entered the paper** is not established.

## Open checks

- Whether the scatter plot in published Figure 5G is drawn from these cells (the figure image was not compared).
- Raw images and counting records behind the RAD51 counts were not available to me.
- No earlier version (preprint, thesis) was searched for or compared.
- The Dunnett p-values here come from SciPy, not GraphPad Prism.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

## Technical notes

- NumPy's `default_rng(seed)` is PCG64. `Generator.normal(mean, sd, 150)` returns `mean + sd * z` with `z` the standard-normal stream, so the replay uses stream positions 0–149 for every column.
- The replay kit found Olaparib at stream positions 1–149 only because the first cell (15) sits at the upper bound, where the draw (18.2) cannot be fitted; the full recipe covers 0–149.
- `floor(3 + 1.66 z)` equals `round(2.5 + 1.66 z)`; the kit expresses Veh as the latter.
- The "Generator details" table below comes from the screen's own fits (`round()` with non-round fitted means for VIC1911 and Olaparib+VIC1911, and stream positions where the screen's fit applied). It reproduces 523 of 530 cells it claims; the floor-and-clip recipe above covers all 600 cells of the sheet, 592 of them exactly.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | jciinsight-11-196665-s297.xlsx [Figure 5G], column 'RAD51 loci in C4-2B cells' | `rng = np.random.default_rng(1)`, then `rng.normal(2.5, 1.66, 150)` | — | 0–149 | 143 of 143 |
| F2B1 | jciinsight-11-196665-s297.xlsx [Figure 5G], column 'VIC1911' | `rng = np.random.default_rng(2)`, then `rng.normal(2.5089826186530004, 1.6136708015813088, 150)` | — | 0–149 | 137 of 140 |
| F3B1 | jciinsight-11-196665-s297.xlsx [Figure 5G], column 'Olaparib' | `rng = np.random.default_rng(3)`, then `rng.normal(8, 5, 150)` | — | 1–149 | 113 of 113 |
| F4B1 | jciinsight-11-196665-s297.xlsx [Figure 5G], column 'Olaparib+VIC1911' | `rng = np.random.default_rng(4)`, then `rng.normal(3.4566522858706428, 2.3313508294034, 150)` | — | 0–149 | 130 of 134 |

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
| `README.md` | this write-up |
| `JCI-Insight-2026-PMC13232484-10.1172--jci.insight.196665-rad51-foci-counts.csv` | transcription of sheet 'Figure 5G' |
| `figure_S5D.csv` | transcription of sheet 'Figure S5D' (comparison only) |
| `replay.py` | regenerates the 600 cells with NumPy; writes `compare.csv` |
| `compare.csv` | published, generated, diff and recipe value per cell |
| `checks.py` | consistency checks that need no generator |
| `controls.py` | the same recipes with other seeds, and on sheet 'Figure S5D' |
| `screen/` | the original screen's findings and run metadata; `screen/figure_S5D/` holds the two screens of sheet 'Figure S5D' |
| `requirements.txt` | `numpy`, `scipy`, `openpyxl` |
| `sources/` | local copy of the supplementary spreadsheet (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python controls.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding support). "This work is the result of NIH funding, in whole or in part, and is subject to the NIH Public Access Policy. Through acceptance of this federal funding, the NIH has been given a right to make the work publicly available in PubMed Central. NIH/NCI 5 T32 CA260293-02 (to GG). Department of Defense PC220607 (to JY). Prostate Cancer Foundation Challenge Award 2017CHAL2008 (to JY). NIH/NCI R01CA178999, R01CA254403, R01CA301614, and U54CA274513 (to DSY). Department of Defense BC220744 (to DSY). Department of Defense LC240534 (to SKR)."
