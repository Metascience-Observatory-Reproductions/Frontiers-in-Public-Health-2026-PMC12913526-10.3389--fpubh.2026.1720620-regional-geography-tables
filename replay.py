"""Replay the published values of Data Sheet 1 from NumPy RandomState(42) and compare
every claimed cell with the published files in published/.

One stream, drawn in order (positions are 0-based indices of random_sample() doubles):
  dim_region.csv               lat 0-9, lon 10-19, area_km2 20-29, population_total 30-39
  rel_geo_adjacency_static.csv border_length_km 6702-6721; distance_km derived (haversine)
  fact_demography_yearly.csv   urban, age_0_4, age_5_14, age_65p for each row, 61084-61163;
                               age_15_64 = 100 - the three unrounded age draws;
                               population_total and density_per_km2 from dim_region
  fact_actions_weekly.csv      coverage_pct of the 437 non-vaccine rows, at the positions in
                               action_stream_positions.csv (66502-69811)

A cell counts as reproduced when the published number equals the generated value rounded to
the printed decimals (population: int()), and for coverage_pct when the printed 17-digit value
equals the generated double exactly. Writes compare.csv; exits non-zero on any mismatch.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PUB = HERE / 'published'


def read(name):
    return list(csv.DictReader(open(PUB / name, encoding='utf-8')))


u = np.random.RandomState(42).random_sample(69812)   # NumPy's legacy Mersenne Twister stream

rows_out = []
tally = {}


def compare(file, row, key, column, published, generated, decimals, rule='round', draw=''):
    """decimals: printed decimals; rule 'round', 'int' (truncation) or 'exact' (full double)."""
    pub = float(published)
    if rule == 'exact':
        ok = repr(float(generated)) == published
    elif rule == 'int':
        ok = pub == math.floor(generated)
    else:
        ok = pub == round(generated, decimals)
    d = pub - generated
    rows_out.append({'file': file, 'data_row': row, 'key': key, 'column': column,
                     'stream_position': draw, 'published': published,
                     'generated': repr(float(generated)), 'diff': '0' if d == 0 else f'{d:.2e}'})
    k = tally.setdefault((file, column), [0, 0])
    k[0] += ok
    k[1] += 1


# ---- dim_region.csv: lat, lon, area_km2, population_total -------------------------------
lat = 18 + 17 * u[0:10]
lon = 100 + 20 * u[10:20]
area = 5000 + 85000 * u[20:30]
pop = 800000 + 19200000 * u[30:40]
region = read('dim_region.csv')
for i, r in enumerate(region):
    compare('dim_region.csv', i + 1, r['region_id'], 'lat', r['lat'], lat[i], 4, draw=i)
    compare('dim_region.csv', i + 1, r['region_id'], 'lon', r['lon'], lon[i], 4, draw=10 + i)
    compare('dim_region.csv', i + 1, r['region_id'], 'area_km2', r['area_km2'], area[i], 1, draw=20 + i)
    compare('dim_region.csv', i + 1, r['region_id'], 'population_total', r['population_total'],
            pop[i], 0, 'int', draw=30 + i)

# ---- rel_geo_adjacency_static.csv: border_length_km, distance_km ------------------------
idx = {f'R{i:02d}': i - 1 for i in range(1, 11)}
for k, r in enumerate(read('rel_geo_adjacency_static.csv')):
    i, j = idx[r['origin_id']], idx[r['dest_id']]
    key = f"{r['origin_id']}->{r['dest_id']}"
    compare('rel_geo_adjacency_static.csv', k + 1, key, 'border_length_km', r['border_length_km'],
            50 + 200 * u[6702 + k], 1, draw=6702 + k)
    p1, p2 = math.radians(lat[i]), math.radians(lat[j])
    dp, dl = p2 - p1, math.radians(lon[j] - lon[i])
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    compare('rel_geo_adjacency_static.csv', k + 1, key, 'distance_km', r['distance_km'],
            2 * 6371 * math.asin(math.sqrt(a)), 1)

# ---- fact_demography_yearly.csv ----------------------------------------------------------
for k, r in enumerate(read('fact_demography_yearly.csv')):
    i, base = idx[r['region_id']], 61084 + 4 * k
    key = f"{r['region_id']} {r['year']}"
    f = 'fact_demography_yearly.csv'
    urban = 40 + 50 * u[base]
    a04 = 5 + 4 * u[base + 1]
    a514 = 10 + 5 * u[base + 2]
    a65 = 7 + 13 * u[base + 3]
    compare(f, k + 1, key, 'population_total', r['population_total'], pop[i], 0, 'int', draw=30 + i)
    compare(f, k + 1, key, 'density_per_km2', r['density_per_km2'],
            math.floor(pop[i]) / round(area[i], 1), 2)
    compare(f, k + 1, key, 'age_0_4_pct', r['age_0_4_pct'], a04, 1, draw=base + 1)
    compare(f, k + 1, key, 'age_5_14_pct', r['age_5_14_pct'], a514, 1, draw=base + 2)
    compare(f, k + 1, key, 'age_15_64_pct', r['age_15_64_pct'], 100 - a04 - a514 - a65, 1)
    compare(f, k + 1, key, 'age_65p_pct', r['age_65p_pct'], a65, 1, draw=base + 3)
    compare(f, k + 1, key, 'urban_pct', r['urban_pct'], urban, 1, draw=base)

# ---- fact_actions_weekly.csv: coverage_pct ------------------------------------------------
RANGE = {'mask': (20, 80), 'school_close': (60, 95), 'travel_limit': (10, 50),
         'vector_control': (20, 70)}
actions = read('fact_actions_weekly.csv')
for p in csv.DictReader(open(HERE / 'action_stream_positions.csv', encoding='utf-8')):
    k = int(p['data_row'])
    r = actions[k - 1]
    lo, hi = RANGE[r['action_type']]
    pos = int(p['stream_position'])
    compare('fact_actions_weekly.csv', k, f"{r['region_id']} {r['week_end_date']} {r['action_type']}",
            'coverage_pct', r['coverage_pct'], lo + (hi - lo) * u[pos], 0, 'exact', draw=pos)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)

ok = n = 0
for (file, column), (k_ok, k_n) in tally.items():
    print(f'{file:30s} {column:18s} {k_ok:4d} of {k_n:4d}')
    ok += k_ok
    n += k_n
print(f'\n{ok} of {n} published cells reproduced from NumPy RandomState(42).')
sys.exit(0 if ok == n else 1)
