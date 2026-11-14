"""Negative controls for replay.py: is the match specific to the seeds 1-4?

Applies each column's recipe (mean, sd, top from replay.py) to seeds 0-99 and counts the cells
equal to the published count. Only NumPy; run after replay.py.
"""
from pathlib import Path
import csv

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'JCI-Insight-2026-PMC13232484-10.1172--jci.insight.196665-rad51-foci-counts.csv')))
RECIPE = {'Veh': (1, 3.0, 1.66, 5), 'VIC1911': (2, 3.0, 1.66, 5), 'Olaparib': (3, 8.0, 5.0, 15),
          'Olaparib+VIC1911': (4, 4.0, 2.34, 7)}
for col, (seed, mean, sd, top) in RECIPE.items():
    pub = np.array([float(r[col]) for r in rows])
    counts = []
    for s in range(100):
        x = np.clip(np.floor(np.random.default_rng(s).normal(mean, sd, len(pub))), 0, top)
        counts.append(int((x == pub).sum()))
    other = [c for s, c in enumerate(counts) if s != seed]
    print(f'{col}: seed {seed} matches {counts[seed]} of {len(pub)}; the other 99 seeds match {min(other)}-{max(other)} '
          f'(median {int(np.median(other))})')
# the same four recipes applied to the PC3 sheet (Figure S5D), seeds 0-99
rows2 = list(csv.DictReader(open(HERE / 'figure_S5D.csv')))
best = {}
for col, (seed, mean, sd, top) in RECIPE.items():
    pub = np.array([float(r[col]) for r in rows2])
    best[col] = max(int((np.clip(np.floor(np.random.default_rng(s).normal(mean, sd, 150)), 0, top) == pub).sum()) for s in range(100))
print('Figure S5D with the same four recipes, best of 100 seeds per column: '
      + ', '.join(f'{c} {b} of 150' for c, b in best.items()))
