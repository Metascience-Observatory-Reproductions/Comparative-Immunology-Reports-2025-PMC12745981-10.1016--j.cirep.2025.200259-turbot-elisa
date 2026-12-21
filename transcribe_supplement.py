"""Transcribe the per-fish ELISA tables and the statistics tables from the supplementary
file mmc1.docx into CSV (cell text kept exactly as printed).

Needs python-docx and the supplement saved as sources/mmc1.docx
(https://doi.org/10.1016/j.cirep.2025.200259, "Supplementary material").
The CSVs it writes are committed, so nothing else in this repository needs the .docx.
"""

import csv
from pathlib import Path

import docx

HERE = Path(__file__).resolve().parent
doc = docx.Document(HERE / 'sources' / 'mmc1.docx')


def cells(i):
    return [[c.text.strip() for c in r.cells] for r in doc.tables[i].rows]


# Per-fish ELISA tables: docx table index -> the label printed above it in the supplement
ELISA = {4: '1d', 11: '2d', 18: '3d'}
with open(HERE / 'elisa_absorbances.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['table', 'Nº', 'G-1', 'G-2', 'G-3', 'G-4', 'G-5', 'G-6'])
    for i, label in ELISA.items():
        rows = cells(i)
        assert rows[1][0] == 'Nº' and rows[1][1] == 'G-1'
        for r in rows[2:]:
            vals = r[1:] + [''] * (7 - len(r))
            w.writerow([label, r[0]] + vals)

# ANOVA tables ("ANOVA text") and Tukey tables, with the label printed above each.
# The supplement labels them "Table 1b", "Table e", "Table 2b", ... ; the label used here is
# the experiment number (1-3) plus the letter printed (b/c for cytotoxicity, e/f for ELISA).
ANOVA = {2: '1b', 5: '1e', 9: '2b', 12: '2e', 16: '3b', 19: '3e'}
TUKEY = {3: '1c', 6: '1f', 10: '2c', 13: '2f', 17: '3c', 20: '3f'}
with open(HERE / 'anova_tables.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['table', 'Source', 'sum_sq', 'df', 'F', 'PR(>F)'])
    for i, label in ANOVA.items():
        rows = cells(i)
        assert rows[0] == ['Source', 'sum_sq', 'df', 'F', 'PR(>F)']
        for r in rows[1:]:
            w.writerow([label] + r)
with open(HERE / 'tukey_tables.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['table', 'group1', 'group2', 'meandiff', 'p-adj', 'lower', 'upper'])
    for i, label in TUKEY.items():
        rows = cells(i)
        head = [c for c in rows[0] if c]
        assert head == ['group1', 'group2', 'meandiff', 'p-adj', 'lower', 'upper'], head
        for r in rows[1:]:
            w.writerow([label] + [c for j, c in enumerate(r) if rows[0][j]])
print('wrote elisa_absorbances.csv, anova_tables.csv, tukey_tables.csv')
