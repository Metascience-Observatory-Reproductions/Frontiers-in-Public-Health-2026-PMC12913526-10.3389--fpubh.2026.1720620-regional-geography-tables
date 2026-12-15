# Reproducing data in "Dynamic spatiotemporal graph attention networks for cross-regional multi-disease forecasting and intervention optimization" with a random number generator

**Summary**

- 657 of 657 cells in four files of the paper's supplementary Data Sheet 1 equal the output of
  NumPy's `RandomState(42)`: the region coordinates, areas and populations (`dim_region.csv`),
  the demography table (`fact_demography_yearly.csv`), the border lengths and distances of the
  adjacency table (`rel_geo_adjacency_static.csv`), and the 437 full-precision `coverage_pct`
  values of the intervention table (`fact_actions_weekly.csv`).
- Each drawn column is `uniform(low, high)`, for example latitude `uniform(18, 35)` and population
  `uniform(800000, 20000000)`. All of them come from one stream, seeded once, in file order.
  Population density, centroid distances and the 15–64 age share are calculated from the drawn
  values.
- The paper attributes these data to real sources: population "from the United Nations World
  Population Prospects", adjacency "based on the GADM administrative division vectors", and
  policies from the "Oxford COVID-19 Government Response Tracker (OxCGRT)" (section 3.2). The
  data dictionary in Data Sheet 1 labels one of these columns, `border_length_km`, as
  "(synthetic)". The paper does not say that any of the data were simulated.
- Figure 4 plots the ten regions at the `dim_region.csv` coordinates. All ten points lie within
  0.025° of a published circle in panel A.

**Paper.** Siyan Liu, Lixing Cao. "Dynamic spatiotemporal graph attention networks for
cross-regional multi-disease forecasting and intervention optimization." *Frontiers in Public
Health* 2026; 14: 1720620.
[doi:10.3389/fpubh.2026.1720620](https://doi.org/10.3389/fpubh.2026.1720620) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12913526).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at
   [doi:10.3389/fpubh.2026.1720620](https://doi.org/10.3389/fpubh.2026.1720620) and download its
   supplementary file **Data Sheet 1** (`Data_Sheet_1.ZIP`; also in the PMC Open Access bucket as
   `https://pmc-oa-opendata.s3.amazonaws.com/PMC12913526.1/Data_Sheet_1.ZIP`). Unzip it. The values
   are in the folder `Raw date/silver/`:
   - `dim_region.csv`, columns `lon`, `lat`, `area_km2`, `population_total` (rows R01–R10);
   - `fact_demography_yearly.csv`, every column except `region_id` and `year` (20 rows,
     2023 and 2024);
   - `rel_geo_adjacency_static.csv`, columns `border_length_km` and `distance_km` (20 rows);
   - `fact_actions_weekly.csv`, column `coverage_pct` of every row whose `action_type` is not
     `vaccine` (437 of its 657 rows).

   The folder `published/` of this repository holds unchanged copies of these four files and of
   `Raw date/dicts/data_dictionary.csv`, so you can check them against the originals.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Public-Health-2026-PMC12913526-10.3389--fpubh.2026.1720620-regional-geography-tables.git
   cd Frontiers-in-Public-Health-2026-PMC12913526-10.3389--fpubh.2026.1720620-regional-geography-tables
   ```
3. **Install.** Python 3 and NumPy:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy
   versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   dim_region.csv                 lat                  10 of   10
   dim_region.csv                 lon                  10 of   10
   dim_region.csv                 area_km2             10 of   10
   dim_region.csv                 population_total     10 of   10
   rel_geo_adjacency_static.csv   border_length_km     20 of   20
   rel_geo_adjacency_static.csv   distance_km          20 of   20
   fact_demography_yearly.csv     population_total     20 of   20
   fact_demography_yearly.csv     density_per_km2      20 of   20
   fact_demography_yearly.csv     age_0_4_pct          20 of   20
   fact_demography_yearly.csv     age_5_14_pct         20 of   20
   fact_demography_yearly.csv     age_15_64_pct        20 of   20
   fact_demography_yearly.csv     age_65p_pct          20 of   20
   fact_demography_yearly.csv     urban_pct            20 of   20
   fact_actions_weekly.csv        coverage_pct        437 of  437

   657 of 657 published cells reproduced from NumPy RandomState(42).
   ```
   Success is the last line `657 of 657 published cells reproduced from NumPy RandomState(42).`
   and exit status 0. It writes `compare.csv` with the published value, the generated value and
   their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   lat = rs.uniform(18, 35, 10)
   lon = rs.uniform(100, 120, 10)
   area = rs.uniform(5000, 90000, 10)
   pop = rs.uniform(800000, 20000000, 10)
   for i in range(3):
       print(f"R{i+1:02d}", round(lon[i], 4), round(lat[i], 4), round(area[i], 1), int(pop[i]))
   ```
   It prints:
   ```
   R01 100.4117 24.3672 57007.5 12464861
   R02 119.3982 34.1621 16857.0 4074063
   R03 116.6489 30.4439 29832.3 2048990
   ```
   These are the first three rows of `dim_region.csv`: for example `R01` has `lon` 100.4117,
   `lat` 24.3672, `area_km2` 57007.5 and `population_total` 12464861 (cells E2, F2, G2 and H2 of
   the file), and `R03` has `area_km2` 29832.3 and `population_total` 2048990 (G4, H4).

## Dataset

The article's Data availability statement says: "The original contributions presented in the
study are included in the article/Supplementary material, further inquiries can be directed to
the corresponding author." Data Sheet 1 has no caption; it holds weekly cases, weather, mobility,
healthcare and intervention files for ten regions, `Region 1` to `Region 10` (R01–R10).

What the paper says about these data (section 3.2, "Data sources and preprocessing"):

- "The data for this study were obtained from open databases and licensed health surveillance
  systems."
- "The geographic adjacency matrix was constructed based on the GADM administrative division
  vectors."
- "Regarding policies and interventions, the intensity of policies during COVID-19 was measured
  using the Oxford COVID-19 Government Response Tracker (OxCGRT)."
- "Population and medical resource characteristics are from the United Nations World Population
  Prospects"
- Table 2 ("Data sources and fields") lists a "Census/population registry" source at
  "Regional (10 regions)" granularity with key variables "population_total, age_structure,
  urban_pct", and a "Policy database" source with "npi_mask_lvl, npi_school_lvl, vaccine_doses".

Section 3.3 says: "Geographical adjacency is represented as a binary matrix and may incorporate
distance or boundary length as edge attributes." Section 4.1 describes "R05 representing a “hub”
node characterized by both high burden and high mobility (Figures 4A,B)".

## Finding

`generate.py` writes every reproduced value. Its first part makes the three region tables:

```python
# Regenerates the region, demography and adjacency tables and the action coverage values
# of the paper's Data Sheet 1 from one NumPy RandomState seeded with 42.
import csv
import math
import os

import numpy as np

rs = np.random.RandomState(42)
regions = [f'R{i:02d}' for i in range(1, 11)]
os.makedirs('generated', exist_ok=True)

# dim_region.csv: four uniform columns, one draw per region (draws 0-39)
lat = rs.uniform(18, 35, 10)                 # draws 0-9,   printed to 4 decimals
lon = rs.uniform(100, 120, 10)               # draws 10-19, printed to 4 decimals
area = rs.uniform(5000, 90000, 10)           # draws 20-29, printed to 1 decimal
pop = rs.uniform(800000, 20000000, 10)       # draws 30-39, printed as int()
with open('generated/dim_region.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['region_id', 'lon', 'lat', 'area_km2', 'population_total'])
    for i in range(10):
        w.writerow([regions[i], round(lon[i], 4), round(lat[i], 4), round(area[i], 1), int(pop[i])])

# draws 40-6701 are used by something not reconstructed here
rs.random_sample(6662)

# rel_geo_adjacency_static.csv: each region borders the previous and the next ID (R10 borders R01), two rows per region
with open('generated/rel_geo_adjacency_static.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['origin_id', 'dest_id', 'is_adjacent', 'border_length_km', 'distance_km'])
    for i in range(10):
        for j in [(i - 1) % 10, (i + 1) % 10]:
            border = rs.uniform(50, 250)     # draws 6702-6721, one per row
            # distance: haversine between the unrounded centroids, Earth radius 6371 km
            p1, p2 = math.radians(lat[i]), math.radians(lat[j])
            dp, dl = p2 - p1, math.radians(lon[j] - lon[i])
            a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
            distance = 2 * 6371 * math.asin(math.sqrt(a))
            w.writerow([regions[i], regions[j], 1, round(border, 1), round(distance, 1)])

# draws 6722-61083 are used by something not reconstructed here
rs.random_sample(54362)

# fact_demography_yearly.csv: years 2023 and 2024, four draws per row (draws 61084-61163)
with open('generated/fact_demography_yearly.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['region_id', 'year', 'population_total', 'density_per_km2', 'age_0_4_pct',
                'age_5_14_pct', 'age_15_64_pct', 'age_65p_pct', 'urban_pct'])
    for year in [2023, 2024]:
        for i in range(10):
            urban = rs.uniform(40, 90)
            age_0_4 = rs.uniform(5, 9)
            age_5_14 = rs.uniform(10, 15)
            age_65p = rs.uniform(7, 20)
            age_15_64 = 100 - age_0_4 - age_5_14 - age_65p     # from the unrounded draws
            density = int(pop[i]) / round(area[i], 1)
            w.writerow([regions[i], year, int(pop[i]), round(density, 2), round(age_0_4, 1),
                        round(age_5_14, 1), round(age_15_64, 1), round(age_65p, 1), round(urban, 1)])
# first 58 of 132 lines; the full program is generate.py
```

The rest of `generate.py` takes draws 66502–69811 and sets each non-vaccine `coverage_pct` of
`fact_actions_weekly.csv` to `low + (high - low) * u` at a listed stream position, with
`(low, high)` = (20, 80) for mask, (60, 95) for school_close, (10, 50) for travel_limit and
(20, 70) for vector_control.

- **Ranges.** Every drawn column is uniform on round bounds: `lat` 18–35, `lon` 100–120,
  `area_km2` 5,000–90,000, `population_total` 800,000–20,000,000 (truncated to an integer),
  `border_length_km` 50–250, `urban_pct` 40–90, `age_0_4_pct` 5–9, `age_5_14_pct` 10–15,
  `age_65p_pct` 7–20, and `coverage_pct` as above.
- **Stream positions** (0-based `random_sample()` draws): `lat` 0–9, `lon` 10–19, `area_km2`
  20–29, `population_total` 30–39, `border_length_km` 6702–6721, the demography table 61084–61163
  (four draws per row: urban, ages 0–4, 5–14, 65+), `coverage_pct` 66502–69811 in file row order.
- **Beyond the screen.** The screen matched 69 cells (see "Generator details"); its `lon` block
  starts at draw 11, but R01's `lon` (draw 10) reproduces too. The demography age and urban
  columns, the three derived columns and `coverage_pct` were found by this reproduction.
- **Derived columns.** `density_per_km2` = `population_total` / rounded `area_km2` (the
  unrounded area gives the same 20 values); `distance_km` is the haversine distance between the
  unrounded centroids with an Earth radius of 6,371 km (the rounded centroids give the same 20
  values); `age_15_64_pct` = 100 minus the three unrounded age draws (the rounded draws give only
  12 of 20). The 2024 rows repeat the 2023 `population_total` and `density_per_km2`.
- **No draws.** The adjacency is a ring of region IDs; `cost_local_currency` is coverage ×
  intensity × a unit cost (observation 8).
- The paper does not say that any of these values were simulated.

See "How to reproduce" for running and checking it.

## Published vs generated values

`dim_region.csv`, all rows:

<table>
<tr><th rowspan="2">region_id</th><th colspan="2"><code>lon</code></th><th colspan="2"><code>lat</code></th><th colspan="2"><code>area_km2</code></th><th colspan="2"><code>population_total</code></th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>R01</td><td>100.4117</td><td>100.4117</td><td>24.3672</td><td>24.3672</td><td>57007.5</td><td>57007.5</td><td>12464861</td><td>12464861</td></tr>
<tr><td>R02</td><td>119.3982</td><td>119.3982</td><td>34.1621</td><td>34.1621</td><td>16857.0</td><td>16857.0</td><td>4074063</td><td>4074063</td></tr>
<tr><td>R03</td><td>116.6489</td><td>116.6489</td><td>30.4439</td><td>30.4439</td><td>29832.3</td><td>29832.3</td><td>2048990</td><td>2048990</td></tr>
<tr><td>R04</td><td>104.2468</td><td>104.2468</td><td>28.1772</td><td>28.1772</td><td>36140.8</td><td>36140.8</td><td>19018602</td><td>19018602</td></tr>
<tr><td>R05</td><td>103.6365</td><td>103.6365</td><td>20.6523</td><td>20.6523</td><td>43765.9</td><td>43765.9</td><td>19340135</td><td>19340135</td></tr>
<tr><td>R06</td><td>103.6681</td><td>103.6681</td><td>20.6519</td><td>20.6519</td><td>71740.0</td><td>71740.0</td><td>16321229</td><td>16321229</td></tr>
<tr><td>R07</td><td>106.0848</td><td>106.0848</td><td>18.9874</td><td>18.9874</td><td>21972.3</td><td>21972.3</td><td>6648584</td><td>6648584</td></tr>
<tr><td>R08</td><td>110.4951</td><td>110.4951</td><td>32.725</td><td>32.725</td><td>48709.9</td><td>48709.9</td><td>2675304</td><td>2675304</td></tr>
<tr><td>R09</td><td>108.6389</td><td>108.6389</td><td>28.219</td><td>28.219</td><td>55355.2</td><td>55355.2</td><td>13937274</td><td>13937274</td></tr>
<tr><td>R10</td><td>105.8246</td><td>105.8246</td><td>30.0372</td><td>30.0372</td><td>8948.3</td><td>8948.3</td><td>9250927</td><td>9250927</td></tr>
</table>

`fact_demography_yearly.csv`, first and last rows of each year:

<table>
<tr><th rowspan="2">region_id, year</th><th colspan="2"><code>density_per_km2</code></th><th colspan="2"><code>age_0_4_pct</code></th><th colspan="2"><code>age_5_14_pct</code></th><th colspan="2"><code>age_15_64_pct</code></th><th colspan="2"><code>age_65p_pct</code></th><th colspan="2"><code>urban_pct</code></th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>R01 2023</td><td>218.65</td><td>218.65</td><td>5.2</td><td>5.2</td><td>14.4</td><td>14.4</td><td>67.5</td><td>67.5</td><td>12.9</td><td>12.9</td><td>87.3</td><td>87.3</td></tr>
<tr><td>R02 2023</td><td>241.68</td><td>241.68</td><td>9.0</td><td>9.0</td><td>14.4</td><td>14.4</td><td>57.9</td><td>57.9</td><td>18.8</td><td>18.8</td><td>66.3</td><td>66.3</td></tr>
<tr><td colspan="13">rows omitted; see compare.csv</td></tr>
<tr><td>R10 2023</td><td>1033.82</td><td>1033.82</td><td>6.2</td><td>6.2</td><td>10.4</td><td>10.4</td><td>69.1</td><td>69.1</td><td>14.3</td><td>14.3</td><td>85.8</td><td>85.8</td></tr>
<tr><td>R01 2024</td><td>218.65</td><td>218.65</td><td>7.9</td><td>7.9</td><td>12.7</td><td>12.7</td><td>67.3</td><td>67.3</td><td>12.2</td><td>12.2</td><td>64.2</td><td>64.2</td></tr>
<tr><td colspan="13">rows omitted; see compare.csv</td></tr>
<tr><td>R10 2024</td><td>1033.82</td><td>1033.82</td><td>7.7</td><td>7.7</td><td>11.6</td><td>11.6</td><td>61.1</td><td>61.1</td><td>19.7</td><td>19.7</td><td>73.0</td><td>73.0</td></tr>
</table>

`rel_geo_adjacency_static.csv`, first and last rows:

<table>
<tr><th rowspan="2">origin -> dest</th><th colspan="2"><code>border_length_km</code></th><th colspan="2"><code>distance_km</code></th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>R01->R10</td><td>125.8</td><td>125.8</td><td>826.8</td><td>826.8</td></tr>
<tr><td>R01->R02</td><td>110.6</td><td>110.6</td><td>2134.2</td><td>2134.2</td></tr>
<tr><td>R02->R01</td><td>141.9</td><td>141.9</td><td>2134.2</td><td>2134.2</td></tr>
<tr><td colspan="5">rows omitted; see compare.csv</td></tr>
<tr><td>R10->R09</td><td>204.5</td><td>204.5</td><td>340.0</td><td>340.0</td></tr>
<tr><td>R10->R01</td><td>65.1</td><td>65.1</td><td>826.8</td><td>826.8</td></tr>
</table>

`fact_actions_weekly.csv`, first and last of the 437 reproduced `coverage_pct` cells (printed and
generated with all their digits):

| data row | region, week, action | stream position | published `coverage_pct` | generated |
|---|---|---|---|---|
| 1 | R01 2023-01-22 mask | 66502 | 37.89184070653463 | 37.89184070653463 |
| 2 | R01 2023-02-05 school_close | 66507 | 90.80495083986972 | 90.80495083986972 |
| 3 | R01 2023-02-12 school_close | 66510 | 94.14915457448143 | 94.14915457448143 |
| 650 | R10 2024-10-27 mask | 69800 | 75.0333398430293 | 75.0333398430293 |
| 654 | R10 2024-11-17 mask | 69811 | 73.04619487638399 | 73.04619487638399 |

`compare.csv` has all 657 pairs.

## Figure 4 compared with Data Sheet 1

Figure 4 ("Spatial distribution") draws one circle per region; the article's description of the
figure says "Locations are plotted by latitude and longitude." `make_overlays.py` reads the figure
from the article PDF, calibrates both axes on the figure's labelled ticks (100.0 and 120.0;
34 and 20), and finds the centres of the filled circles.

| panel | file points | circles detected | file points within ±0.1° of a circle | largest distance |
|---|---|---|---|---|
| 4A | 10 | 9 | 10 | 0.025° |
| 4B | 10 | 9 | 8 | 4.649° |

- **Panel A** plots the `dim_region.csv` coordinates: all ten points lie on a circle, the
  largest distance being 0.025°. R05 and R06 are 0.03° apart in the file and share one circle,
  with their labels printed on top of each other.
- **Panel B** plots the same positions. The automatic count finds 8 of 10 because red flow lines
  cross the circles of R03 (not detected) and R09 (split in two). In the overlay both points sit
  on their circles.

## Figure overlays

Red `+`: the (lon, lat) of each region in `dim_region.csv`, all reproduced by `replay.py`, drawn
with the figure's own axis calibration.

![Fig. 4: published, and with the dim_region.csv values drawn on top](overlays/figure_4_overlay.png)

Fig. 4 of Liu et al. 2026 (CC BY 4.0), with the dim_region.csv values drawn on top.

## Supporting observations (`python checks.py`)

1. The drawn blocks do not overlap and follow the files' row order (the four demography columns
   interleave, four draws per row), as one program seeded once would draw them.
2. and 3. Every drawn column lies within its uniform bounds (e.g. `lat` 18.9874–34.1621 within
   18–35, `age_0_4_pct` 5.2–9 within 5–9, `border_length_km` 65.1–236 within 50–250).
4. `population_total` and `density_per_km2` are identical in 2023 and 2024 for all ten regions,
   while the age shares and `urban_pct` change between the years (R01 `urban_pct` 87.3, then
   64.2). The four printed age shares add to 99.9–100.1.
5. The adjacency table links each region only to the previous and next ID (R10 wraps to R01). A
   pair's shared border has two different lengths depending on direction in 10 of 10 pairs
   (R01→R10 125.8 km, R10→R01 65.1 km).
6. R05 and R06 are listed 3.3 km apart, with areas of 43,765.9 and 71,740.0 km².
7. The data dictionary in Data Sheet 1 describes `border_length_km` as "Shared border length
   (synthetic)". It does not list the columns of `dim_region.csv` or
   `fact_demography_yearly.csv`.
8. `cost_local_currency` equals round(`coverage_pct` × `intensity_level` × unit, 2), with unit 10
   (mask), 12 (school_close), 50 (travel_limit) and 8 (vector_control), in 437 of 437 rows; for
   vaccine rows it is 2.5 × `doses_given` in 220 of 220.
9. The 437 reproduced `coverage_pct` values are printed with 11–15 decimals; vaccine rows with 2.
10. and 11. Figure 4: see the table above (panel A 10 of 10, panel B 8 of 10 by automatic
   detection).
12. and 13. `rngdetect screen` of `fact_healthcare_weekly.csv` and `fact_weather_weekly.csv`
   (6 columns each; input and output under `screen/`): no match.

## Data Sheet 2

Data Sheet 2 (`anlysis_Code.py`) is a figure script that reads the Data Sheet 1 files; it does
not create them. It draws some figure quantities from NumPy seed 42 under comments such as
"生成预测值 (模拟)" ("generate predicted values (simulated)"), e.g. Figure 6's predicted series as
`d_cases.values * (1 + np.random.normal(0, 0.1, len(d_cases)))`. Its layouts of Figures 6, 8 and
14 differ from the published ones, so it is not the script that drew them; it is not analysed
further here.

## Not explained

- **Stream gaps.** Draws 40–6701, 6722–61083 and 61164–66501, and those between the
  `coverage_pct` positions, are not reconstructed. The weekly files and the vaccine and intensity
  columns are possible users; whole-column screens of the weather and healthcare files found no
  match.
- **Which weeks have an action.** The rows of `fact_actions_weekly.csv` (week, action type,
  intensity) are taken as given; only the coverage of each row is generated.
- **Vaccine rows.** `coverage_pct` (0.01–0.48, two decimals) and `doses_given` were not
  reproduced.

## Open checks

- Reconstruct the program that drew positions 40–6701 and 6722–61083 (for example, the weekly
  cases or mobility) and the per-week decision draws of the actions table.
- Compare Figures 5–14 with the Data Sheet 1 files (e.g. Figure 6's observed national series with
  the summed `cases_new`).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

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
| F1B1 | , column 'lat' | `np.random.seed(42)`, then `18 + 17 * np.random.random_sample(10)` | `rng(42)`, then `18 + 17 * rand(10, 1)` | 0–9 | 10 of 10 |
| F1B2 | , column 'area_km2' | `np.random.seed(42)`, then `5000 + 85000 * np.random.random_sample(30)` | `rng(42)`, then `5000 + 85000 * rand(30, 1)` | 20–29 | 10 of 10 |
| F1B3 | , column 'population_total' | `np.random.seed(42)`, then `800000 + 19200000 * np.random.random_sample(40)` | `rng(42)`, then `800000 + 19200000 * rand(40, 1)` | 30–39 | 10 of 10 |
| F1B4 | , column 'lon' | `np.random.seed(42)`, then `100 + 20 * np.random.random_sample(20)` | `rng(42)`, then `100 + 20 * rand(20, 1)` | 11–19 | 9 of 9 |
| F2B1 | , column 'population_total' | `np.random.seed(42)`, then `800000 + 19200000 * np.random.random_sample(40)` | `rng(42)`, then `800000 + 19200000 * rand(40, 1)` | 30–39 | 10 of 10 |
| F3B1 | , column 'border_length_km' | `np.random.seed(42)`, then `50 + 200 * np.random.random_sample(6722)` | `rng(42)`, then `50 + 200 * rand(6722, 1)` | 6702–6721 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `published/` | unchanged copies of the four Data Sheet 1 files and its `data_dictionary.csv` |
| `generate.py` | the generating program (writes `generated/`) |
| `replay.py` | regenerates every cell, compares, writes `compare.csv`; exits non-zero on a mismatch |
| `compare.csv` | file, row, key, column, stream position, published, generated, diff |
| `find_action_positions.py` | finds the stream position of each `coverage_pct` value; writes `action_stream_positions.csv` |
| `action_stream_positions.csv` | data row, region, week, action type and stream position of the 437 coverage values |
| `checks.py` | supporting observations that need no generator |
| `make_overlays.py` | draws `dim_region.csv` on Figure 4 (needs the article PDF in `sources/`); writes `figure_comparison.csv` and `overlays/figure_4_overlay.png` |
| `figure_comparison.csv` | Figure 4 point agreement per panel |
| `overlays/figure_4_overlay.png` | Figure 4, published and with the file's points |
| `screen/` | `rngdetect screen` input and output for the weather and healthcare files |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The author(s) declared that financial support was received for this work and/or its publication. This research was supported by Scientific Research Project from Jiangsu Commission of Health (F202151)."
