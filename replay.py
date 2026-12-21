"""Regenerate the per-fish ELISA absorbances of supplementary Tables 1d and 2d (mmc1.docx)
with NumPy's legacy generator and compare every cell with the transcription in
elisa_absorbances.csv. Writes compare.csv; exits non-zero if any claimed cell differs.

Recipe for each group: 10 standard normal draws, standardised to mean 0 and sample SD 1
(ddof=1), scaled to the group's mean and SD as printed in the article's Table 1 or Table 2,
and rounded to 3 decimals.
- Table 1d: np.random.seed(42) once; groups G-1 to G-6 take draws 0-59 in order.
- Table 2d: group G-k is drawn after np.random.seed(41 + k), i.e. seeds 42-46.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Mean and SD of the ELISA absorbance as printed in the article (Table 1 and Table 2,
# row "ELISA (absorbance), mean±SD").
TABLE1 = {'G-1': (0.120, 0.045), 'G-2': (0.175, 0.041), 'G-3': (0.696, 0.025),
          'G-4': (0.583, 0.225), 'G-5': (0.597, 0.030), 'G-6': (0.476, 0.049)}
TABLE2 = {'G-1': (0.208, 0.072), 'G-2': (0.248, 0.061), 'G-3': (0.452, 0.012),
          'G-4': (1.001, 0.266), 'G-5': (0.465, 0.066)}

# Published cells the recipe does not reproduce (listed under "Not explained" in README.md).
# Key: (table, column, row Nº).
NOT_CLAIMED = {
    ('1d', 'G-1', 2): 'printed 0.001 below the rounded generated value',
    ('1d', 'G-1', 5): 'printed 0.001 below the rounded generated value',
    ('1d', 'G-1', 6): 'printed 0.001 below the rounded generated value',
    ('1d', 'G-4', 1): 'printed 0.001 below the rounded generated value',
    ('1d', 'G-4', 5): 'printed 0.001 below the rounded generated value',
    ('1d', 'G-5', 8): 'printed 0.001 below the rounded generated value',
    ('2d', 'G-4', 10): 'printed 1.1335; generated value rounds to 1.335',
}


def scaled(z, mean, sd):
    """Standardise the draws (sample SD, ddof=1) and rescale to the target mean and SD."""
    return mean + sd * (z - z.mean()) / z.std(ddof=1)


generated = {}   # (table, column) -> 10 unrounded values

# Table 1d: one seed, six groups drawn in order
np.random.seed(42)
for col, (mean, sd) in TABLE1.items():
    generated[('1d', col)] = scaled(np.random.standard_normal(10), mean, sd)

# Table 2d: one seed per group, 42 to 46
for k, (col, (mean, sd)) in enumerate(TABLE2.items()):
    np.random.seed(42 + k)
    generated[('2d', col)] = scaled(np.random.standard_normal(10), mean, sd)

# ---- compare with the published cells -------------------------------------------------
published = list(csv.DictReader(open(HERE / 'elisa_absorbances.csv', encoding='utf-8')))
out = []
n_claimed = ok_claimed = 0
unexpected = []
for (table, col), values in generated.items():
    rows = [r for r in published if r['table'] == table]
    for i, r in enumerate(rows):
        row = int(r['Nº'])
        pub_text = r[col]
        pub = float(pub_text)
        gen = float(values[i])
        same = abs(round(gen, 3) - pub) < 1e-9
        claimed = (table, col, row) not in NOT_CLAIMED
        if claimed:
            n_claimed += 1
            ok_claimed += same
            if not same:
                unexpected.append((table, col, row, pub_text, round(gen, 3)))
        d = pub - gen
        out.append({'table': table, 'column': col, 'Nº': row,
                    'published': pub_text, 'generated': repr(gen),
                    'diff': '0' if d == 0 else f'{d:.2e}'})

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for table, label in (('1d', 'Table 1d (seed 42, draws 0-59)'), ('2d', 'Table 2d (seeds 42-46)')):
    cells = [o for o in out if o['table'] == table]
    hit = sum(abs(round(float(o['generated']), 3) - float(o['published'])) < 1e-9 for o in cells)
    print(f'{label}: {hit} of {len(cells)} cells equal the generated value rounded to 3 decimals')
for (table, col, row), why in NOT_CLAIMED.items():
    print(f'  not reproduced: Table {table} {col} row {row}: {why}')
for u in unexpected:
    print('  MISMATCH in a claimed cell:', u)
print(f'{ok_claimed} of {n_claimed} claimed cells reproduced exactly at the printed precision.')
sys.exit(0 if ok_claimed == n_claimed else 1)
