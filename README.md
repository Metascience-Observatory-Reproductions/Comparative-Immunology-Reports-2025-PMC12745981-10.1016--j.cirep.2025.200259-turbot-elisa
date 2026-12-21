# Reproducing data in "A serum cytotoxicity assay for measuring the resistance of turbot to the ciliate Philasterides dicentrarchi" with a random number generator

**Summary**

- 103 of the 110 per-fish ELISA absorbances in supplementary Tables 1d and 2d (file `mmc1.docx`)
  equal NumPy legacy normal draws: Table 1d from `np.random.seed(42)` (draws 0–59, six groups in
  order), Table 2d from seeds 42, 43, 44, 45 and 46 (one seed per group).
- Recipe for each group of 10 fish: draw 10 standard normal values, standardise them to mean 0
  and sample SD 1, scale them to the mean ± SD printed for that group in the article's Table 1 or
  Table 2, and round to 3 decimals.
- The paper presents these values as ELISA absorbances measured in serum from 10 bled fish per
  group. It does not say that any values were simulated.
- The ANOVA and Tukey tables printed under Table 2 in the supplement (Table 2b and 2c) list six
  groups, but Table 2 has five. They equal, to every printed digit, the ANOVA and Tukey test of
  the generated Table 1 ELISA groups rounded to 5 decimals.

**Paper.** Guliás P., Sueiro R. A., González O., Brea C., Macías J., Leiro J. M., Lamas J.
"A serum cytotoxicity assay for measuring the resistance of turbot to the ciliate
Philasterides dicentrarchi." *Comparative Immunology Reports* 2025; 9: 200259.
[doi:10.1016/j.cirep.2025.200259](https://doi.org/10.1016/j.cirep.2025.200259) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12745981).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article
   ([doi:10.1016/j.cirep.2025.200259](https://doi.org/10.1016/j.cirep.2025.200259), or
   [PMC12745981](https://pmc.ncbi.nlm.nih.gov/articles/PMC12745981/)) and download its
   supplementary material, the Word file `mmc1.docx`. In it:
   - "Table 1d. Experimental ELISA data": 10 rows (Nº 1–10) by 6 groups (G-1 to G-6);
   - "Table 2d. Experimental ELISA data": 10 rows by 5 groups (G-1 to G-5);
   - the article's Table 1 and Table 2, row "ELISA (absorbance), mean±SD", give the group means
     and SDs used by the recipe.

   `elisa_absorbances.csv` in this repository is a transcription of the per-fish tables 1d, 2d
   and 3d, cell text as printed (column `table`, then `Nº`, then the groups).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Comparative-Immunology-Reports-2025-PMC12745981-10.1016--j.cirep.2025.200259-turbot-elisa.git
   cd Comparative-Immunology-Reports-2025-PMC12745981-10.1016--j.cirep.2025.200259-turbot-elisa
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` generator (`np.random.seed`), whose stream has not
   changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Table 1d (seed 42, draws 0-59): 54 of 60 cells equal the generated value rounded to 3 decimals
   Table 2d (seeds 42-46): 49 of 50 cells equal the generated value rounded to 3 decimals
     not reproduced: Table 1d G-1 row 2: printed 0.001 below the rounded generated value
     not reproduced: Table 1d G-1 row 5: printed 0.001 below the rounded generated value
     not reproduced: Table 1d G-1 row 6: printed 0.001 below the rounded generated value
     not reproduced: Table 1d G-4 row 1: printed 0.001 below the rounded generated value
     not reproduced: Table 1d G-4 row 5: printed 0.001 below the rounded generated value
     not reproduced: Table 1d G-5 row 8: printed 0.001 below the rounded generated value
     not reproduced: Table 2d G-4 row 10: printed 1.1335; generated value rounds to 1.335
   103 of 103 claimed cells reproduced exactly at the printed precision.
   ```
   Success is the last line `103 of 103 ...` and exit status 0. The script writes `compare.csv`
   with the published value, the exact generated value and their difference for all 110 cells.
5. **Check it by hand, without this repository's code.** In a plain Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   z = np.random.standard_normal(10)              # group G-1 of Table 1d
   x = 0.120 + 0.045 * (z - z.mean()) / z.std(ddof=1)
   print(np.round(x, 3))
   np.random.seed(44)
   z = np.random.standard_normal(10)              # group G-3 of Table 2d
   print(np.round(0.452 + 0.012 * (z - z.mean()) / z.std(ddof=1), 3))
   ```
   prints
   ```
   [0.123 0.084 0.132 0.187 0.078 0.078 0.19  0.14  0.063 0.126]
   [0.446 0.465 0.464 0.438 0.439 0.437 0.47  0.453 0.452 0.458]
   ```
   The first line is Table 1d, column G-1: rows 1, 3, 4 and 7–10 (0.123, 0.132, 0.187, 0.190,
   0.140, 0.063, 0.126) are the printed values; rows 2, 5 and 6 are printed 0.001 lower (0.083,
   0.077, 0.077; see "Not explained"). The second line is Table 2d, column G-3, all ten rows
   (0.446, 0.465, 0.464, 0.438, 0.439, 0.437, 0.470, 0.453, 0.452, 0.458).

## Table

The supplement gives, for each of three vaccination experiments, the per-fish data behind the
article's Tables 1–3, followed by ANOVA and Tukey tables. Its heading for Table 1 says:
"Data on cytotoxicity, presented as the log₂ of the inverse serum dilution that completely killed
the ciliates, and the levels of specific antibodies measured by ELISA (expressed as absorbance),
are included. All data are presented as the mean (x̄) ± standard deviation (SD) (N=10)."

What the article says about these values:
- Table 1 caption: "Each group consisted of 10 fish." and "The levels of specific antibodies in
  serum, measured by ELISA (expressed as absorbance), are also included."
- Methods: "Thirty days after administration of the booster, 10 fish per group were bled by
  caudal vein puncture." and "Serum antibody levels were determined in ten fish per group, in
  triplicate, using an indirect enzyme-linked immunosorbent assay (ELISA), as previously
  described".
- Data and protocols: "A file containing the results obtained from each experiment and the
  corresponding statistical analysis is included. All raw data and detailed protocols are
  available upon request."
- Data availability: "Data will be made available on request."

The article and supplement contain no sentence about simulated, synthetic or randomly generated
values (searched: simulat, random, synthetic, seed, hypothetical, illustrat, example).

## Finding

```python
import numpy as np

# ELISA absorbance, mean and SD per group, as printed in the article
TABLE1 = [(0.120, 0.045),   # G-1  PBS serum, OldC ciliates
          (0.175, 0.041),   # G-2  PBS serum, NewC ciliates
          (0.696, 0.025),   # G-3  Vaccine (OldC) serum, OldC ciliates
          (0.583, 0.225),   # G-4  Vaccine (OldC) serum, NewC ciliates
          (0.597, 0.030),   # G-5  Vaccine (NewC) serum, OldC ciliates
          (0.476, 0.049)]   # G-6  Vaccine (NewC) serum, NewC ciliates
TABLE2 = [(0.208, 0.072),   # G-1  PBS
          (0.248, 0.061),   # G-2  M763
          (0.452, 0.012),   # G-3  Yeast
          (1.001, 0.266),   # G-4  Ciliates + M763
          (0.465, 0.066)]   # G-5  Ciliates + yeast

# Supplementary Table 1d: one seed, the six groups drawn one after another
np.random.seed(42)
for group, (mean, sd) in enumerate(TABLE1, start=1):
    z = np.random.standard_normal(10)                      # 10 fish
    z = (z - z.mean()) / z.std(ddof=1)                     # mean 0, sample SD 1
    values = np.round(mean + sd * z, 3)                    # printed absorbances
    print('Table 1d G-%d' % group, values.tolist())

# Supplementary Table 2d: one seed per group, 42 for G-1 up to 46 for G-5
for group, (mean, sd) in enumerate(TABLE2, start=1):
    np.random.seed(41 + group)
    z = np.random.standard_normal(10)
    z = (z - z.mean()) / z.std(ddof=1)
    values = np.round(mean + sd * z, 3)
    print('Table 2d G-%d' % group, values.tolist())
```

- **Distribution.** Each group is 10 standard normal draws, rescaled so that the group's sample
  mean and SD (ddof=1) equal the mean ± SD printed in the article's Table 1 or Table 2, then
  rounded to 3 decimals. Because of the rescaling, the printed table summaries are the recipe's
  targets; the per-fish columns reproduce them (observation 1).
- **Stream positions.** Table 1d: draws 0–9 (G-1), 10–19 (G-2), …, 50–59 (G-6) of seed 42.
  Table 2d: draws 0–9 of seeds 42, 43, 44, 45 and 46. Table 1d G-1 and Table 2d G-1 use the same
  ten draws with different targets.
- **Reproduced:** 54 of 60 cells of Table 1d and 49 of 50 cells of Table 2d. The 7 others are
  listed under "Not explained"; each is within 0.001 of a generated value or differs by one
  inserted digit.
- **Derived values.** The supplement's ANOVA/Tukey tables are recomputed from the per-fish
  values in `checks.py` (observations 2–5). Table 2b/2c match the generated Table 1 groups
  rounded to 5 decimals, not the printed 3-decimal values.
- The screen's replay kit ("Generator details" below) fits Table 1d G-4 alone with a plain
  `normal(loc, scale)` call and reproduces 7 of its 10 cells; the standardising recipe above
  reproduces 8 of 10 and explains the other columns and tables as well.
- The paper does not say that the values were simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

Generated values rounded to 3 decimals, from `compare.csv`; **bold**: published cells not
reproduced.

Supplementary Table 1d (seed 42):

<table>
<tr><th rowspan="2">Nº</th><th colspan="2">G-1</th><th colspan="2">G-2</th><th colspan="2">G-3</th><th colspan="2">G-4</th><th colspan="2">G-5</th><th colspan="2">G-6</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>0.123</td><td>0.123</td><td>0.193</td><td>0.193</td><td>0.748</td><td>0.748</td><td><b>0.525</b></td><td>0.526</td><td>0.630</td><td>0.630</td><td>0.485</td><td>0.485</td></tr>
<tr><td>2</td><td><b>0.083</b></td><td>0.084</td><td>0.193</td><td>0.193</td><td>0.696</td><td>0.696</td><td>1.008</td><td>1.008</td><td>0.611</td><td>0.611</td><td>0.435</td><td>0.435</td></tr>
<tr><td>3</td><td>0.132</td><td>0.132</td><td>0.231</td><td>0.231</td><td>0.705</td><td>0.705</td><td>0.641</td><td>0.641</td><td>0.602</td><td>0.602</td><td>0.415</td><td>0.415</td></tr>
<tr><td>4</td><td>0.187</td><td>0.187</td><td>0.114</td><td>0.114</td><td>0.659</td><td>0.659</td><td>0.436</td><td>0.436</td><td>0.595</td><td>0.595</td><td>0.505</td><td>0.505</td></tr>
<tr><td>5</td><td><b>0.077</b></td><td>0.078</td><td>0.124</td><td>0.124</td><td>0.686</td><td>0.686</td><td><b>0.805</b></td><td>0.806</td><td>0.556</td><td>0.556</td><td>0.534</td><td>0.534</td></tr>
<tr><td>6</td><td><b>0.077</b></td><td>0.078</td><td>0.187</td><td>0.187</td><td>0.706</td><td>0.706</td><td>0.404</td><td>0.404</td><td>0.581</td><td>0.581</td><td>0.527</td><td>0.527</td></tr>
<tr><td>7</td><td>0.190</td><td>0.190</td><td>0.163</td><td>0.163</td><td>0.667</td><td>0.667</td><td>0.685</td><td>0.685</td><td>0.590</td><td>0.590</td><td>0.404</td><td>0.404</td></tr>
<tr><td>8</td><td>0.140</td><td>0.140</td><td>0.235</td><td>0.235</td><td>0.714</td><td>0.714</td><td>0.259</td><td>0.259</td><td><b>0.640</b></td><td>0.641</td><td>0.441</td><td>0.441</td></tr>
<tr><td>9</td><td>0.063</td><td>0.063</td><td>0.169</td><td>0.169</td><td>0.684</td><td>0.684</td><td>0.383</td><td>0.383</td><td>0.617</td><td>0.617</td><td>0.485</td><td>0.485</td></tr>
<tr><td>10</td><td>0.126</td><td>0.126</td><td>0.141</td><td>0.141</td><td>0.694</td><td>0.694</td><td>0.683</td><td>0.683</td><td>0.547</td><td>0.547</td><td>0.530</td><td>0.530</td></tr>
</table>

Supplementary Table 2d (seeds 42–46):

<table>
<tr><th rowspan="2">Nº</th><th colspan="2">G-1</th><th colspan="2">G-2</th><th colspan="2">G-3</th><th colspan="2">G-4</th><th colspan="2">G-5</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>0.213</td><td>0.213</td><td>0.250</td><td>0.250</td><td>0.446</td><td>0.446</td><td>1.098</td><td>1.098</td><td>0.501</td><td>0.501</td></tr>
<tr><td>2</td><td>0.150</td><td>0.150</td><td>0.174</td><td>0.174</td><td>0.465</td><td>0.465</td><td>1.159</td><td>1.159</td><td>0.566</td><td>0.566</td></tr>
<tr><td>3</td><td>0.228</td><td>0.228</td><td>0.209</td><td>0.209</td><td>0.464</td><td>0.464</td><td>0.988</td><td>0.988</td><td>0.525</td><td>0.525</td></tr>
<tr><td>4</td><td>0.315</td><td>0.315</td><td>0.198</td><td>0.198</td><td>0.438</td><td>0.438</td><td>1.037</td><td>1.037</td><td>0.364</td><td>0.364</td></tr>
<tr><td>5</td><td>0.140</td><td>0.140</td><td>0.290</td><td>0.290</td><td>0.439</td><td>0.439</td><td>0.758</td><td>0.758</td><td>0.484</td><td>0.484</td></tr>
<tr><td>6</td><td>0.140</td><td>0.140</td><td>0.206</td><td>0.206</td><td>0.437</td><td>0.437</td><td>0.412</td><td>0.412</td><td>0.426</td><td>0.426</td></tr>
<tr><td>7</td><td>0.321</td><td>0.321</td><td>0.266</td><td>0.266</td><td>0.470</td><td>0.470</td><td>1.167</td><td>1.167</td><td>0.436</td><td>0.436</td></tr>
<tr><td>8</td><td>0.240</td><td>0.240</td><td>0.365</td><td>0.365</td><td>0.453</td><td>0.453</td><td>0.863</td><td>0.863</td><td>0.387</td><td>0.387</td></tr>
<tr><td>9</td><td>0.117</td><td>0.117</td><td>0.316</td><td>0.316</td><td>0.452</td><td>0.452</td><td>1.194</td><td>1.194</td><td>0.434</td><td>0.434</td></tr>
<tr><td>10</td><td>0.217</td><td>0.217</td><td>0.205</td><td>0.205</td><td>0.458</td><td>0.458</td><td><b>1.1335</b></td><td>1.335</td><td>0.528</td><td>0.528</td></tr>
</table>

## Supplementary figures compared with the per-fish tables

The supplement plots the ELISA groups as bar graphs ("Bar graph showing means ± standard
deviation"). `make_overlays.py` measures each bar top and error-bar cap on the published raster
image, calibrated with the figure's own tick gridlines, and compares them with the mean and SD
recomputed from `elisa_absorbances.csv` (`figure_comparison.csv`):

| figure | bars | cells reproduced | max \|bar top − file mean\| | max \|half error bar − SD (ddof=0)\| | max \|half error bar − SD (ddof=1)\| | 1 pixel |
|---|---|---|---|---|---|---|
| Figure 2 (after Table 1d) | 6 | 54 of 60 | 0.0010 | 0.0004 | 0.0117 | 0.0023 |
| Figure 4 (Table 2 section) | 5 | 49 of 50 | 0.0005 | 0.0003 | 0.0123 | 0.0013 |

- **Figure 2** plots the Table 1d values: every bar top is within half a pixel of the file mean,
  and every error bar is the population SD (ddof=0) of the file's 10 values, not the sample SD
  printed in the tables.
- **Figure 4** plots the Table 2d values as printed, including 1.1335 in G-4: the G-4 bar top is
  at 0.9809, the file mean with 1.1335 (0.9809), not 1.0011 (the mean with 1.335, which is also
  the article's Table 2 value 1.001).

## Figure overlays

The article is licensed CC BY-NC-ND 4.0, so the published bar graphs are not reproduced here.
Each image is a replot from `elisa_absorbances.csv`: dots are the file's values (red: reproduced
by `replay.py`, blue: not), grey bars and dark error bars are the file's mean ± SD (solid ddof=1,
dotted ddof=0), and orange marks are the bar top and error-bar ends measured on the published
figure.

![Fig. S2: replotted from elisa_absorbances.csv, with the measured published bars](overlays/figure_S2_replot.png)

Fig. S2: replot of the values behind supplementary Figure 2 of Guliás et al. 2025 (CC BY-NC-ND 4.0), with the positions measured on the published figure in orange.

![Fig. S4: replotted from elisa_absorbances.csv, with the measured published bars](overlays/figure_S4_replot.png)

Fig. S4: replot of the values behind supplementary Figure 4 (Table 2 section) of Guliás et al. 2025 (CC BY-NC-ND 4.0), with the positions measured on the published figure in orange.

## Blocks by seed

One generator (NumPy legacy `RandomState`, normal draws) and 5 seeds:

| seed | blocks | cells reproduced | draws used | where |
|---|---|---|---|---|
| 42 | 7 | 64 | 0–59 | Table 1d G-1 to G-6 (draws 0–59, 54 cells); Table 2d G-1 (draws 0–9, 10 cells) |
| 43 | 1 | 10 | 0–9 | Table 2d G-2 |
| 44 | 1 | 10 | 0–9 | Table 2d G-3 |
| 45 | 1 | 9 | 0–9 | Table 2d G-4 (rows 1–9) |
| 46 | 1 | 10 | 0–9 | Table 2d G-5 |
| total | 11 | 103 | | |

Seed 42 is restarted for Table 2d, so Table 1d G-1 and Table 2d G-1 come from the same ten draws;
the Table 2d seeds then count up by one per group.

## Supporting observations (`python checks.py`)

1. **The columns reproduce the article's summaries.** All 15 per-fish ELISA columns (Tables 1d,
   2d, 3d) give the mean ± SD printed in the article, except Table 2d G-4: 0.981±0.245 from the
   column against 1.001±0.266 printed. With row 10 read as 1.335 the column gives 1.001±0.266.
2. **Supplement Table 1e/1f** (ELISA ANOVA and Tukey) equal the ANOVA (sum_sq 2.8457 / 0.5246,
   F 58.5899) and all 15 Tukey rows recomputed from Table 1d as printed.
3. **Supplement Table 2b/2c**, printed in the Table 2 section where the cytotoxicity statistics
   belong, list six groups (df 5, 54) although Table 2 has five. Their values (sum_sq 2.84545 /
   0.52432, F 58.61126, and all 15 Tukey rows) equal the ANOVA and Tukey test of the generated
   Table 1 ELISA groups rounded to 5 decimals. Rounded to 3 or 4 decimals, or unrounded, the
   generated groups give 4, 12 and 14 of 15 Tukey rows; Table 1d as printed gives 1 of 15.
4. **Supplement Table 2e/2f** equal the ANOVA (F 64.6891) and all 10 Tukey rows recomputed from
   Table 2d as printed, with 1.1335; with 1.335 the ANOVA would be F 59.4210 and no Tukey row
   would match.
5. **Supplement Table 3e/3f** equal the ANOVA (F 55.3433) and all 6 Tukey rows recomputed from
   Table 3d.
6. **The six Table 1d near-misses still follow the draws.** With column-specific constants
   (mean 0.1196 for G-1, 0.5970 / SD 0.0298 for G-5) an affine map of the same draws reproduces
   G-1 and G-5 completely; for G-4 any affine map reproduces at most 9 of 10.
7. **Bar graphs:** see the figure comparison above.
8. **Table 3d is not reproduced:** the best correlation of any of its columns with a 10-draw
   window of seeds 0–1023 (normal and uniform, draws 0–399) is 0.9839, against 0.9998 or more
   for the reproduced columns.

## Not explained

- **Six Table 1d cells** (G-1 rows 2, 5, 6; G-4 rows 1, 5; G-5 row 8) are printed 0.001 below
  the generated value rounded to 3 decimals. The unrounded generated values (0.08351, 0.07754,
  0.07754, 0.52571, 0.80553, 0.64064) are each above a rounding boundary by 0.00001–0.00021.
  With these cells the printed column means are 0.0002, 0.0001 and 0.0001 lower than the targets
  (0.1198, 0.5829, 0.5969). The step that changed them is not identified.
- **Table 2d G-4 row 10** is printed as 1.1335, the only 4-decimal value in the table. The
  generated value rounds to 1.335. The article's Table 2 summary (1.001±0.266) equals the column with
  1.335; the supplement's ANOVA, Tukey test and bar graph equal the column with 1.1335.
- **Table 3d** (ELISA, experiment 3) is not reproduced by any seed or generator tried
  (observation 8; `screen/table3d_out/` holds an `rngdetect screen --deep` run with no hit).
  The screen also did not flag 10 of the 11 reproduced columns, so a clean screen of 10-value
  columns is weak evidence.
- **Cytotoxicity tables** (1a, 2a, 3a) hold small integers (log₂ titres); with 10 integer values
  per column, a seed search cannot distinguish a match from chance, and they were not tested.

## Open checks

- The Spearman correlations reported in the Results (ρ = −0.75, p = 0.084; ρ = −0.40,
  p = 0.42) were not recomputed.
- The supplement's Table 2b/2c, under the Table 2 heading, do not belong to the Table 2a
  cytotoxicity data (five groups); the statistics of Table 2a are not printed anywhere.
- No earlier version (thesis, preprint) of this work was looked for.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why
  the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | mmc1.docx [table 5], column 'G-4' | `np.random.seed(42)`, then `np.random.normal(0.6437951848547244, 0.19659448855511047, 40)` | — | 30–39 | 7 of 10 |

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
| `elisa_absorbances.csv` | supplementary Tables 1d, 2d and 3d (per-fish ELISA absorbances), transcribed |
| `anova_tables.csv`, `tukey_tables.csv` | the supplement's ANOVA and Tukey tables, transcribed |
| `transcribe_supplement.py` | writes the three CSVs above from `sources/mmc1.docx` |
| `replay.py` | regenerates Tables 1d and 2d with NumPy and writes `compare.csv` |
| `compare.csv` | published, generated and diff for all 110 cells |
| `checks.py` | summaries, ANOVA and Tukey recomputations, seed search for Table 3d |
| `make_overlays.py` | measures the supplement's bar graphs, writes `figure_comparison.csv` and the replots |
| `figure_comparison.csv` | per-bar comparison of the published bar graphs with the file's values |
| `overlays/` | replots of supplementary Figures 2 and 4 |
| `screen/` | `rngdetect screen` input and output for Table 3d |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This study was financially supported by grant PID2020–113087RB-I00 from the Ministerio de Ciencia e Innovación (Spain) and the European Regional Development Fund (ERDF) (European Union), grant IDI-20200702 from the Ministerio de Economía, Industria y Competitividad, grant 2021-PG042 from the Xunta de Galicia (Spain) (Axudas para a consolidación e estruturación de unidades de investigación competitivas e outras accións de fomento nas universidades do SUG), and by the Programa de Ciencias Mariñas de Galicia (2022-CP084) funded by Next Generation EU and the Fondo Europeo Marítimo de Pesca e Acuicultura (FEMP/FEMPA)."
