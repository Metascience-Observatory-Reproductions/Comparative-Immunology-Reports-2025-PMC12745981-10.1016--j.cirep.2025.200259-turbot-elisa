"""Compare the ELISA bar graphs in the supplement (mmc1.docx) with the per-fish values of
Tables 1d and 2d.

- Supplementary "Figure 2" (after Table 1d; docx image word/media/image3.png) plots the
  Table 1 ELISA groups G-1..G-6.
- Supplementary "Figure 4" in the Table 2 section (word/media/image7.png) plots the Table 2
  ELISA groups G-1..G-5.

For each bar the script measures, on the published image, the top of the bar and the centre
line of the upper and lower error-bar caps, and converts pixels to absorbance with the
figure's own tick gridlines (constants below). It then recomputes the mean and SD of the
same group from elisa_absorbances.csv (SD with ddof=1 and ddof=0) and writes
figure_comparison.csv.

The article is CC BY-NC-ND 4.0, so images that contain the published figure are written to
sources/overlays_local/ (not committed). The committed images in overlays/ are replots: the
file's values and statistics, and the positions measured on the published bars, with no
published pixels.

Needs sources/mmc1.docx (the supplement) for the measurement and the local overlays.
"""

import csv
import zipfile
from io import BytesIO
from pathlib import Path

import matplotlib
import matplotlib.patches
matplotlib.use('Agg')
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
from PIL import Image             # noqa: E402

HERE = Path(__file__).resolve().parent
DOCX = HERE / 'sources' / 'mmc1.docx'

# Axis calibration: pixel row of two labelled y ticks in each image (the centre of the dashed
# gridline drawn at that tick), as far apart as the gridlines allow.
FIGS = {
    'S2': dict(image='word/media/image3.png', table='1d', groups=['G-1', 'G-2', 'G-3', 'G-4', 'G-5', 'G-6'],
               tick_hi=(27.5, 0.8),     # gridline at the "0.8" tick
               tick_lo=(338.5, 0.1),    # gridline at the "0.1" tick
               title='Supplementary Figure 2 (Table 1 ELISA)'),
    'S4': dict(image='word/media/image7.png', table='2d', groups=['G-1', 'G-2', 'G-3', 'G-4', 'G-5'],
               tick_hi=(130.5, 1.2),    # gridline at the "1.2" tick
               tick_lo=(915.5, 0.2),    # gridline at the "0.2" tick
               title='Supplementary Figure 4 (Table 2 ELISA)'),
}


def load_image(name):
    with zipfile.ZipFile(DOCX) as z:
        return np.array(Image.open(BytesIO(z.read(name))).convert('RGB')).astype(int)


def to_value(y, fig):
    (y1, v1), (y0, v0) = fig['tick_hi'], fig['tick_lo']
    return v0 + (y0 - y) * (v1 - v0) / (y0 - y1)


def to_pixel(v, fig):
    (y1, v1), (y0, v0) = fig['tick_hi'], fig['tick_lo']
    return y0 - (v - v0) * (y0 - y1) / (v1 - v0)


def measure(im, fig):
    """Bar top and error-bar cap centres, in pixels, for each bar from left to right."""
    sat = (im.max(2) - im.min(2)) > 25           # coloured bar pixels
    dark = im.sum(2) < 300                        # error bar (dark grey)
    xs = np.where(sat.sum(0) > 5)[0]
    runs = [g for g in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1) if len(g) >= 10]
    bars = []
    for g in runs:
        c = int(round(g.mean()))
        top = np.where(sat[:, g[0] + len(g) // 4])[0].min() - 0.5   # upper edge of the bar
        col = dark[:, c - 1:c + 2].any(1)
        a = b = int(top + 0.5)
        while a > 0 and col[a - 1]:
            a -= 1
        while b < im.shape[0] - 1 and col[b + 1]:
            b += 1
        # cap rows: rows of the run where the dark mark is wider than the vertical line
        width = np.array([dark[y, c - 30:c + 31].sum() for y in range(a, b + 1)])
        wide = np.where(width > 2 * width.min())[0] + a
        upper = wide[wide < (a + b) / 2]
        lower = wide[wide > (a + b) / 2]
        bars.append(dict(x=c, x0=g[0], x1=g[-1], top=top,
                         cap_hi=upper.mean(), cap_lo=lower.mean()))
    return bars


def main():
    pub = list(csv.DictReader(open(HERE / 'elisa_absorbances.csv', encoding='utf-8')))
    cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
    reproduced = {(r['table'], r['column'], int(r['Nº'])) for r in cmp_rows
                  if abs(round(float(r['generated']), 3) - float(r['published'])) < 1e-9}
    have_docx = DOCX.exists()
    rows_out = []
    for key, fig in FIGS.items():
        im = load_image(fig['image']) if have_docx else None
        bars = measure(im, fig) if have_docx else None
        if have_docx:
            assert len(bars) == len(fig['groups']), (key, len(bars))
        stats = []
        for j, grp in enumerate(fig['groups']):
            vals = np.array([float(r[grp]) for r in pub if r['table'] == fig['table']])
            rep = [(fig['table'], grp, int(r['Nº'])) in reproduced for r in pub if r['table'] == fig['table']]
            m, s1, s0 = vals.mean(), vals.std(ddof=1), vals.std(ddof=0)
            st = dict(group=grp, vals=vals, rep=rep, mean=m, sd1=s1, sd0=s0)
            if have_docx:
                b = bars[j]
                st.update(bar=to_value(b['top'], fig), hi=to_value(b['cap_hi'], fig),
                          lo=to_value(b['cap_lo'], fig), px=b)
                rows_out.append({
                    'figure': key, 'table': fig['table'], 'group': grp,
                    'file_mean': f'{m:.4f}', 'file_sd_ddof1': f'{s1:.4f}', 'file_sd_ddof0': f'{s0:.4f}',
                    'cells_reproduced': f'{sum(rep)} of {len(rep)}',
                    'figure_bar_top': f"{st['bar']:.4f}",
                    'figure_cap_upper': f"{st['hi']:.4f}", 'figure_cap_lower': f"{st['lo']:.4f}",
                    'figure_half_error_bar': f"{(st['hi'] - st['lo']) / 2:.4f}",
                    'mean_diff': f"{st['bar'] - m:+.4f}",
                    'half_bar_minus_sd_ddof0': f"{(st['hi'] - st['lo']) / 2 - s0:+.4f}",
                    'half_bar_minus_sd_ddof1': f"{(st['hi'] - st['lo']) / 2 - s1:+.4f}",
                    'pixel_size': f"{abs(to_value(0, fig) - to_value(1, fig)):.4f}",
                })
            stats.append(st)
        if have_docx:
            local_overlay(key, fig, im, stats)
        replot(key, fig, stats)
    if rows_out:
        with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, list(rows_out[0]))
            w.writeheader()
            w.writerows(rows_out)
        print('wrote figure_comparison.csv')


def local_overlay(key, fig, im, stats):
    """Published image | published image with the file's statistics drawn on it (not committed)."""
    out = HERE / 'sources' / 'overlays_local'
    out.mkdir(parents=True, exist_ok=True)
    h, w, _ = im.shape
    f, axes = plt.subplots(1, 2, figsize=(2 * w / 100, h / 100 + 0.6), dpi=100)
    for ax in axes:
        ax.imshow(im.astype(np.uint8))
        ax.set_axis_off()
    ax = axes[1]
    for st in stats:
        b = st['px']
        half = (b['x1'] - b['x0']) / 2
        # file values as short dashes on the left half of the bar
        for v, ok in zip(st['vals'], st['rep']):
            y = to_pixel(v, fig)
            ax.plot([b['x0'] + 0.08 * half, b['x0'] + 0.6 * half], [y, y], color='red' if ok else 'blue', lw=1.2)
        colour = 'red' if all(st['rep']) else 'blue'
        x = b['x'] + 0.45 * half
        ax.plot([x], [to_pixel(st['mean'], fig)], 'o', mfc='none', mec=colour, ms=7, mew=1.5)
        for sd, ls in ((st['sd1'], '-'), (st['sd0'], ':')):
            for v in (st['mean'] - sd, st['mean'] + sd):
                ax.plot([x - 0.25 * half, x + 0.25 * half], [to_pixel(v, fig)] * 2, color=colour, ls=ls, lw=1.5)
    ax.plot([], [], '-', color='red', label='file value, reproduced cell')
    ax.plot([], [], '-', color='blue', label='file value, not reproduced')
    ax.plot([], [], 'o', mfc='none', mec='k', label='file mean')
    ax.plot([], [], '-', color='k', label='mean ± SD (ddof=1)')
    ax.plot([], [], ':', color='k', label='mean ± SD (ddof=0)')
    ax.legend(loc='upper left', fontsize=7, framealpha=0.9)
    axes[0].set_title(f"{fig['title']}: as published", fontsize=9)
    axes[1].set_title('with elisa_absorbances.csv values drawn on top', fontsize=9)
    f.tight_layout()
    f.savefig(out / f'figure_{key}_overlay.png')
    plt.close(f)


def replot(key, fig, stats):
    """Committed replot: the file's values and statistics, and the measured published bars."""
    (HERE / 'overlays').mkdir(exist_ok=True)
    f, ax = plt.subplots(figsize=(7.5, 4.6), dpi=110)
    xs = np.arange(len(stats))
    for i, st in enumerate(stats):
        jitter = np.linspace(-0.25, 0.25, len(st['vals']))
        for dx, v, ok in zip(jitter, st['vals'], st['rep']):
            ax.plot(i - 0.18 + 0.3 * dx, v, 'o', ms=3.5, color='red' if ok else 'blue', alpha=0.8)
        ax.bar(i, st['mean'], width=0.7, color='0.88', zorder=0)
        ax.errorbar(i + 0.08, st['mean'], yerr=st['sd1'], fmt='none', ecolor='0.3', capsize=5, lw=1.2)
        eb = ax.errorbar(i + 0.18, st['mean'], yerr=st['sd0'], fmt='none', ecolor='0.3', capsize=5, lw=1.2)
        eb[2][0].set_linestyle(':')
        if 'bar' in st:
            ax.plot([i - 0.33, i + 0.33], [st['bar']] * 2, color='darkorange', lw=1.4)
            ax.plot([i + 0.28] * 2, [st['lo'], st['hi']], color='darkorange', marker='_', ms=10, mew=2, lw=1.4)
    ax.set_xticks(xs, [st['group'] for st in stats])
    ax.set_ylabel('ELISA absorbance')
    ax.plot([], [], 'o', color='red', ms=4, label='file value, reproduced by replay.py')
    ax.plot([], [], 'o', color='blue', ms=4, label='file value, not reproduced')
    ax.add_patch(matplotlib.patches.Rectangle((0, 0), 0, 0, color='0.88', label='file mean'))
    ax.plot([], [], '-', color='0.3', label='± SD (ddof=1), file')
    ax.plot([], [], ':', color='0.3', label='± SD (ddof=0), file')
    if 'bar' in stats[0]:
        ax.plot([], [], '-', color='darkorange', label='published bar top and error bar (measured)')
        md = max(abs(st['bar'] - st['mean']) for st in stats)
        ax.set_title(f"{fig['title']}: replotted from elisa_absorbances.csv\n"
                     f"{len(stats)} of {len(stats)} published bar tops within {md:.4f} of the file means",
                     fontsize=9)
    else:
        ax.set_title(f"{fig['title']}: replotted from elisa_absorbances.csv", fontsize=9)
    ax.legend(fontsize=7, loc='upper left', framealpha=0.95)
    ax.set_xlim(-0.6, len(stats) - 0.4)
    ax.set_ylim(0, 1.3 * max(max(st['vals']) for st in stats))
    f.tight_layout()
    f.savefig(HERE / 'overlays' / f'figure_{key}_replot.png')
    plt.close(f)


if __name__ == '__main__':
    main()
