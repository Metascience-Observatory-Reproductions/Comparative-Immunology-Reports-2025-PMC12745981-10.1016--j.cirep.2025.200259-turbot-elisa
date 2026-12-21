"""Consistency checks on the supplement's ELISA tables and statistics tables.

Reads elisa_absorbances.csv, anova_tables.csv, tukey_tables.csv and figure_comparison.csv
(all transcribed or written by scripts in this repository). Observations 3, 6 and 8 also draw
NumPy legacy normal draws; everything else needs no generator.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
ELISA = list(csv.DictReader(open(HERE / 'elisa_absorbances.csv', encoding='utf-8')))
ANOVA = list(csv.DictReader(open(HERE / 'anova_tables.csv', encoding='utf-8')))
TUKEY = list(csv.DictReader(open(HERE / 'tukey_tables.csv', encoding='utf-8')))

# Article Tables 1-3, row "ELISA (absorbance), mean±SD", as printed
PRINTED = {
    '1d': {'G-1': '0.120±0.045', 'G-2': '0.175±0.041', 'G-3': '0.696±0.025', 'G-4': '0.583±0.225',
           'G-5': '0.597±0.030', 'G-6': '0.476±0.049'},
    '2d': {'G-1': '0.208±0.072', 'G-2': '0.248±0.061', 'G-3': '0.452±0.012', 'G-4': '1.001±0.266',
           'G-5': '0.465±0.066'},
    '3d': {'G-1': '0.200±0.120', 'G-2': '0.920±0.143', 'G-3': '0.781±0.150', 'G-4': '0.833±0.142'},
}


def column(table, col):
    return np.array([float(r[col]) for r in ELISA if r['table'] == table])


def groups(table):
    return [c for c in PRINTED[table]]


def anova(cs):
    allv = np.concatenate(cs)
    gm = allv.mean()
    ssb = sum(len(c) * (c.mean() - gm) ** 2 for c in cs)
    ssw = sum(((c - c.mean()) ** 2).sum() for c in cs)
    dfb, dfw = len(cs) - 1, len(allv) - len(cs)
    return ssb, ssw, (ssb / dfb) / (ssw / dfw), dfb, dfw


def tukey(cs):
    """Tukey HSD as printed by statsmodels' pairwise_tukeyhsd (meandiff = group2 - group1)."""
    k, n = len(cs), len(cs[0])
    N = k * n
    mse = sum(((c - c.mean()) ** 2).sum() for c in cs) / (N - k)
    se = np.sqrt(mse / n)
    crit = stats.studentized_range.ppf(0.95, k, N - k)
    out = []
    for i in range(k):
        for j in range(i + 1, k):
            md = cs[j].mean() - cs[i].mean()
            p = stats.studentized_range.sf(abs(md) / se, k, N - k)
            out.append((md, p, md - crit * se, md + crit * se))
    return out


def printed_anova(label):
    g = next(r for r in ANOVA if r['table'] == label and r['Source'] == 'Group')
    r = next(r for r in ANOVA if r['table'] == label and r['Source'] == 'Residual')
    return g['sum_sq'], r['sum_sq'], g['F'], g['df'], r['df']


def tukey_agreement(label, cs):
    rows = [r for r in TUKEY if r['table'] == label]
    calc = tukey(cs)
    if len(rows) != len(calc):
        return f'{len(rows)} printed rows vs {len(calc)} pairs from the data'
    ok = 0
    for r, (md, p, lo, hi) in zip(rows, calc):
        nd = lambda s: len(s.split('.')[1]) if '.' in s else 0   # noqa: E731
        same = all(abs(round(v, nd(r[k])) - float(r[k])) < 1e-9
                   for k, v in (('meandiff', md), ('p-adj', p), ('lower', lo), ('upper', hi)))
        ok += same
    return f'{ok} of {len(rows)} rows equal at the printed precision'


def anova_text(res, digits):
    ssb, ssw, F, dfb, dfw = res
    return f'sum_sq {ssb:.{digits}f} / {ssw:.{digits}f}, F {F:.4f}, df {dfb}, {dfw}'


def standardised(z, mean, sd):
    return mean + sd * (z - z.mean()) / z.std(ddof=1)


n = 0


def obs(title):
    global n
    n += 1
    print(f'\n{n}. {title}')


# 1 -------------------------------------------------------------------------------------
obs('Column mean ± SD (ddof=1) of the per-fish tables vs the article tables')
for t in ('1d', '2d', '3d'):
    for g in groups(t):
        v = column(t, g)
        calc = f'{v.mean():.3f}±{v.std(ddof=1):.3f}'
        flag = 'same' if calc == PRINTED[t][g] else 'DIFFERENT'
        print(f'   Table {t} {g}: file {calc}  article {PRINTED[t][g]}  {flag}')
v = column('2d', 'G-4').copy()
v[9] = 1.335
print(f'   Table 2d G-4 with row 10 read as 1.335 instead of 1.1335: {v.mean():.3f}±{v.std(ddof=1):.3f}')

# 2 -------------------------------------------------------------------------------------
obs('Supplement Table 1e/1f (ELISA ANOVA and Tukey) recomputed from Table 1d as printed')
cs1 = [column('1d', g) for g in groups('1d')]
print('   printed   :', 'sum_sq {} / {}, F {}, df {}, {}'.format(*printed_anova('1e')))
print('   from data :', anova_text(anova(cs1), 4))
print('   Tukey 1f  :', tukey_agreement('1f', cs1))

# 3 -------------------------------------------------------------------------------------
obs('Supplement Table 2b/2c (printed under Table 2 as the cytotoxicity ANOVA and Tukey)')
print('   printed 2b      :', 'sum_sq {} / {}, F {}, df {}, {}'.format(*printed_anova('2b')))
print('   Table 2 has 5 groups (df 4, 45); Table 2b and 2c list 6 groups G-1..G-6 (df 5, 54).')
TABLE1 = [(0.120, 0.045), (0.175, 0.041), (0.696, 0.025), (0.583, 0.225), (0.597, 0.030), (0.476, 0.049)]
np.random.seed(42)
gen1 = [standardised(np.random.standard_normal(10), m, s) for m, s in TABLE1]
print('   generated Table 1 ELISA groups (replay.py recipe), rounded to d decimals before the ANOVA:')
for d in (3, 4, 5, 6, None):
    cs = [np.round(c, d) if d else c for c in gen1]
    print(f'     d={d}: ' + anova_text(anova(cs), 5) + f'; Tukey vs 2c: {tukey_agreement("2c", cs)}')
print('   Table 1d as printed: ' + anova_text(anova(cs1), 5) + f'; Tukey vs 2c: {tukey_agreement("2c", cs1)}')

# 4 -------------------------------------------------------------------------------------
obs('Supplement Table 2e/2f (ELISA ANOVA and Tukey) recomputed from Table 2d')
cs2 = [column('2d', g) for g in groups('2d')]
print('   printed           :', 'sum_sq {} / {}, F {}, df {}, {}'.format(*printed_anova('2e')))
print('   Table 2d as printed:', anova_text(anova(cs2), 4), '; Tukey 2f:', tukey_agreement('2f', cs2))
cs2b = [c.copy() for c in cs2]
cs2b[3][9] = 1.335
print('   with 1.335 in G-4 row 10:', anova_text(anova(cs2b), 4), '; Tukey 2f:', tukey_agreement('2f', cs2b))

# 5 -------------------------------------------------------------------------------------
obs('Supplement Table 3e/3f (ELISA ANOVA and Tukey) recomputed from Table 3d')
cs3 = [column('3d', g) for g in groups('3d')]
print('   3e printed:', 'sum_sq {} / {}, F {}, df {}, {}'.format(*printed_anova('3e')),
      '| from Table 3d:', anova_text(anova(cs3), 4), '| Tukey 3f:', tukey_agreement('3f', cs3))

# 6 -------------------------------------------------------------------------------------
obs('Table 1d cells the recipe misses: a column-specific affine map of the same draws')
z = np.random.RandomState(42).standard_normal(60)
for j, g in enumerate(groups('1d')):
    p = column('1d', g)
    zz = z[10 * j:10 * j + 10]
    best = None
    for drop in [None] + list(range(10)):
        idx = [i for i in range(10) if i != drop]
        A, B = [], []
        for i in idx:   # a + b z_i within half a unit of the printed 3rd decimal
            A += [[-1, -zz[i]], [1, zz[i]]]
            B += [-(p[i] - 5e-4), p[i] + 5e-4]
        r = linprog([0, 0], A_ub=A, b_ub=B, bounds=[(None, None)] * 2)
        if r.success:
            best = (drop, r.x)
            break
    drop, (a, b) = best
    m = a + b * zz.mean()
    s = b * zz.std(ddof=1)
    what = 'all 10 cells' if drop is None else f'9 of 10 cells (all but row {drop + 1})'
    print(f'   {g}: draws {10 * j}-{10 * j + 9}: an affine map reproduces {what}; '
          f'e.g. mean {m:.4f}, SD {s:.4f} (article {PRINTED["1d"][g]})')

# 7 -------------------------------------------------------------------------------------
obs('Supplement bar graphs vs the per-fish values (figure_comparison.csv, from make_overlays.py)')
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
for fig in ('S2', 'S4'):
    rows = [r for r in fc if r['figure'] == fig]
    md = max(abs(float(r['mean_diff'])) for r in rows)
    d0 = max(abs(float(r['half_bar_minus_sd_ddof0'])) for r in rows)
    d1 = max(abs(float(r['half_bar_minus_sd_ddof1'])) for r in rows)
    print(f'   Figure {fig} (Table {rows[0]["table"]}): {len(rows)} bars; bar top - file mean: max |diff| {md:.4f}; '
          f'half error bar - SD(ddof=0): max |diff| {d0:.4f}; - SD(ddof=1): max |diff| {d1:.4f}; '
          f'1 pixel = {rows[0]["pixel_size"]}')
g4 = next(r for r in fc if r['figure'] == 'S4' and r['group'] == 'G-4')
print(f'   Figure S4 G-4 bar top {g4["figure_bar_top"]}: file mean with 1.1335 = {column("2d", "G-4").mean():.4f}; '
      f'with 1.335 = {cs2b[3].mean():.4f}')

# 8 -------------------------------------------------------------------------------------
obs('Table 3d: no NumPy legacy window matches (seeds 0-1023, normal and uniform, draws 0-399)')
targets = {g: column('3d', g) for g in groups('3d')}
best = {g: (0, None) for g in targets}
for seed in range(1024):
    for kind in ('normal', 'uniform'):
        rs = np.random.RandomState(seed)
        st = rs.standard_normal(400) if kind == 'normal' else rs.random_sample(400)
        W = np.lib.stride_tricks.sliding_window_view(st, 10)
        Wc = W - W.mean(1, keepdims=True)
        Wc /= np.linalg.norm(Wc, axis=1, keepdims=True)
        for g, v in targets.items():
            vc = (v - v.mean()) / np.linalg.norm(v - v.mean())
            r = Wc @ vc
            i = int(r.argmax())
            if r[i] > best[g][0]:
                best[g] = (r[i], (seed, kind, i))
for g, (r, where) in best.items():
    print(f'   Table 3d {g}: best correlation {r:.4f} at seed {where[0]} {where[1]} draw {where[2]} '
          f'(reproduced Table 1d/2d columns: > 0.9997)')
for t in ('1d', '2d'):
    rs = []
    for j, g in enumerate(groups(t)):
        zz = z[10 * j:10 * j + 10] if t == '1d' else np.random.RandomState(42 + j).standard_normal(10)
        v = column(t, g)
        keep = np.ones(10, bool)
        if t == '2d' and g == 'G-4':
            keep[9] = False
        rs.append(np.corrcoef(zz[keep], v[keep])[0, 1])
    print(f'   Table {t} columns vs their draws: correlation {min(rs):.5f} to {max(rs):.5f}')
