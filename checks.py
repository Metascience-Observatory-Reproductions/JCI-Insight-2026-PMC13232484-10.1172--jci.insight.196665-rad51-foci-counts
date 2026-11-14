"""Consistency checks on the published RAD51 focus counts (no random-number generator needed).

Reads the transcribed sheets 'Figure 5G' (C4-2B cells) and 'Figure S5D' (PC3 cells) and the
compare.csv written by replay.py.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
COLS = ['Veh', 'VIC1911', 'Olaparib', 'Olaparib+VIC1911']


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding='utf-8')))
    return np.array([[float(r[c]) for c in COLS] for r in rows]), [int(r['sheet_row']) for r in rows]


g, rows_g = load('JCI-Insight-2026-PMC13232484-10.1172--jci.insight.196665-rad51-foci-counts.csv')
s, rows_s = load('figure_S5D.csv')

print('1. Size and type (caption of Figure 5G: "150 fields per treatment were evaluated")')
for name, a in (('Figure 5G', g), ('Figure S5D', s)):
    print(f'   {name}: {a.shape[0]} rows x {a.shape[1]} columns; all whole numbers: {bool(np.all(a == np.round(a)))}')

print('2. Range and pile-up at the bounds (Figure 5G)')
for k, c in enumerate(COLS):
    x = g[:, k]
    top = x.max()
    print(f'   {c}: min {x.min():.0f}, max {top:.0f}; n at 0 = {(x == 0).sum()}, n at {top:.0f} = {(x == top).sum()}, '
          f'n at {top - 1:.0f} = {(x == top - 1).sum()}, n at 1 = {(x == 1).sum()}')

print('3. Summary statistics (Figure 5G; the Figure 5G caption names one-way ANOVA with Dunnett\'s test)')
for k, c in enumerate(COLS):
    print(f'   {c}: mean {g[:, k].mean():.3f}, SD {g[:, k].std(ddof=1):.3f}')
f_, p_ = stats.f_oneway(*[g[:, k] for k in range(4)])
print(f'   one-way ANOVA across the 4 columns: F = {f_:.2f}, p = {p_:.2e}')
d = stats.dunnett(g[:, 1], g[:, 2], g[:, 3], control=g[:, 0])
for c, p in zip(COLS[1:], d.pvalue):
    print(f'   Dunnett vs Veh, {c}: p = ' + (f'{p:.2e}' if p > 1e-15 else '< 1e-15'))
print('   (the star annotations on the figure are not in the spreadsheet, so only the direction can be compared:')
print('    the paper reports an increase for olaparib and no increase for VIC-1911 alone)')

print('4. Correlation between columns (rows are fields, not paired measurements)')
cm = np.corrcoef(g.T)
print('   max |r| between different columns: %.3f' % np.max(np.abs(cm - np.eye(4))))

print('5. Sheet Figure S5D (PC3 cells), same layout, for comparison')
for k, c in enumerate(COLS):
    x = s[:, k]
    print(f'   {c}: mean {x.mean():.3f}, SD {x.std(ddof=1):.3f}, min {x.min():.0f}, max {x.max():.0f}, '
          f'n at 0 = {(x == 0).sum()}, n at max = {(x == x.max()).sum()}')
same = [(a, b, int((g[:, a] == s[:, b]).sum())) for a in range(4) for b in range(4)]
print('   cells equal in the same row between Figure 5G and Figure S5D: '
      + '; '.join(f'{COLS[a]}/{COLS[b]}={n}' for a, b, n in same if a == b))
dup = any(np.array_equal(g[:, a], s[:, b]) for a in range(4) for b in range(4))
print(f'   any column of Figure 5G identical to a column of Figure S5D: {dup}')

print('6. Cells the replay does not reproduce (from compare.csv)')
cmp = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
for c in COLS:
    bad = [(r['sheet_row'], r[f'{c}_published'], r[f'{c}_recipe']) for r in cmp if r[f'{c}_published'] != r[f'{c}_recipe']]
    if bad:
        print(f'   {c}: ' + '; '.join(f'row {a}: published {b}, recipe {r}' for a, b, r in bad))
