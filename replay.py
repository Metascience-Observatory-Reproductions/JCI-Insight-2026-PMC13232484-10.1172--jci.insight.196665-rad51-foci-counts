"""Regenerate the RAD51 focus counts in sheet 'Figure 5G' of the supplementary file
jciinsight-11-196665-s297.xlsx (JCI Insight 2026;11(9):e196665) with NumPy only.

Recipe, one seed per column (NumPy's default_rng, i.e. PCG64):
    x = rng.normal(mean, sd, 150)          # = mean + sd * standard normal
    count = clip(floor(x), 0, top)         # whole numbers, held at 0 and at `top`

Writes compare.csv (published, generated = the unrounded draw, diff = published - generated,
and `recipe` = floor-and-clip of the draw, which is what the published count is compared with).
Exits non-zero unless every cell outside KNOWN_MISMATCH equals the recipe's value and every cell
in KNOWN_MISMATCH still differs from it (so the "not reproduced" list in the README stays true).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / 'JCI-Insight-2026-PMC13232484-10.1172--jci.insight.196665-rad51-foci-counts.csv'

# column -> (seed, mean, sd, top)
RECIPE = {
    'Veh': (1, 3.0, 1.66, 5),
    'VIC1911': (2, 3.0, 1.66, 5),
    'Olaparib': (3, 8.0, 5.0, 15),
    'Olaparib+VIC1911': (4, 4.0, 2.34, 7),
}
# cells (sheet_row, column) where the published count is 0 but the recipe gives a larger count
KNOWN_MISMATCH = {(91, 'VIC1911'), (120, 'VIC1911'),
                  (38, 'Olaparib+VIC1911'), (43, 'Olaparib+VIC1911'), (51, 'Olaparib+VIC1911'),
                  (72, 'Olaparib+VIC1911'), (78, 'Olaparib+VIC1911'), (100, 'Olaparib+VIC1911')}

rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
n = len(rows)
gen, rec = {}, {}
for col, (seed, mean, sd, top) in RECIPE.items():
    rng = np.random.default_rng(seed)
    x = rng.normal(mean, sd, n)
    gen[col] = x
    rec[col] = np.clip(np.floor(x), 0, top)

out = []
ok = {c: 0 for c in RECIPE}
bad_expected, bad_unexpected, still_ok = [], [], []
for i, r in enumerate(rows):
    o = {'sheet_row': r['sheet_row']}
    for col in RECIPE:
        pub = float(r[col])
        g = float(gen[col][i])
        d = pub - g
        o[f'{col}_published'] = r[col]
        o[f'{col}_generated'] = repr(g)
        o[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        o[f'{col}_recipe'] = int(rec[col][i])
        match = pub == rec[col][i]
        key = (int(r['sheet_row']), col)
        if match:
            ok[col] += 1
            if key in KNOWN_MISMATCH:
                still_ok.append(key)
        elif key in KNOWN_MISMATCH:
            bad_expected.append(key)
        else:
            bad_unexpected.append(key)
    out.append(o)
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

total = n * len(RECIPE)
for col in RECIPE:
    print(f'{col}: {ok[col]} of {n} cells equal the recipe (seed {RECIPE[col][0]}, '
          f'floor({RECIPE[col][1]:g} + {RECIPE[col][2]:g} z) held to 0..{RECIPE[col][3]})')
if bad_expected:
    print('not reproduced (published 0, recipe larger):', ', '.join(f'row {a} {b}' for a, b in bad_expected))
claimed = total - len(KNOWN_MISMATCH)
reproduced = sum(ok.values())
print(f'\n{reproduced} of {claimed} claimed cells reproduced ({len(bad_expected)} further cells are not reproduced; '
      f'see "Not explained" in README.md)')
fail = bool(bad_unexpected or still_ok or len(bad_expected) != len(KNOWN_MISMATCH))
if bad_unexpected:
    print('UNEXPECTED mismatches:', bad_unexpected)
if still_ok:
    print('cells listed as not reproduced now match:', still_ok)
sys.exit(1 if fail else 0)
