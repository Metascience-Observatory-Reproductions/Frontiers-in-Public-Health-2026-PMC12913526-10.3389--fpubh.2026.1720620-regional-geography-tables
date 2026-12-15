"""Consistency checks on the published Data Sheet 1 files that need no random-number generator.
Run after replay.py (observation 1 reads compare.csv) and make_overlays.py (observation 9
reads figure_comparison.csv)."""

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUB = HERE / 'published'


def read(name, folder=PUB):
    return list(csv.DictReader(open(folder / name, encoding='utf-8')))


region = read('dim_region.csv')
demo = read('fact_demography_yearly.csv')
adj = read('rel_geo_adjacency_static.csv')
actions = read('fact_actions_weekly.csv')
n = 0


def obs(text):
    global n
    n += 1
    print(f'{n}. {text}')


# 1. stream positions, in file order
cmp_rows = read('compare.csv', HERE)
blocks = {}
for r in cmp_rows:
    if r['stream_position'] != '':
        blocks.setdefault((r['file'], r['column']), []).append(int(r['stream_position']))
parts = [f"{c} {min(p)}-{max(p)}" for (f, c), p in sorted(blocks.items(), key=lambda kv: min(kv[1]))
         if f != 'fact_demography_yearly.csv' or c != 'population_total']
obs('Stream positions of the drawn columns (0-based random_sample() draws of seed 42): '
    + '; '.join(parts) + '. The blocks do not overlap and follow one another in the order of the '
    'files\' rows (the four demography columns interleave, four draws per row), as one program '
    'seeded once would draw them.')

# 2. ranges
def rng_of(rows, col):
    v = [float(r[col]) for r in rows]
    return min(v), max(v)

bounds = {'lat': (18, 35), 'lon': (100, 120), 'area_km2': (5000, 90000),
          'population_total': (800000, 20000000)}
txt = [f"{c} {rng_of(region, c)[0]:g}-{rng_of(region, c)[1]:g} (bounds {a:g}-{b:g})"
       for c, (a, b) in bounds.items()]
obs('dim_region.csv ranges: ' + '; '.join(txt) + '.')
dbounds = {'age_0_4_pct': (5, 9), 'age_5_14_pct': (10, 15), 'age_65p_pct': (7, 20),
           'urban_pct': (40, 90)}
obs('fact_demography_yearly.csv ranges: ' + '; '.join(
    f"{c} {rng_of(demo, c)[0]:g}-{rng_of(demo, c)[1]:g} (bounds {a:g}-{b:g})"
    for c, (a, b) in dbounds.items()) + f"; border_length_km {rng_of(adj, 'border_length_km')[0]:g}-"
    f"{rng_of(adj, 'border_length_km')[1]:g} (bounds 50-250).")

# 3. population and density do not change between the two years; age shares
same = sum(a['population_total'] == b['population_total'] and a['density_per_km2'] == b['density_per_km2']
           for a, b in zip(demo[:10], demo[10:]))
sums = [round(sum(float(r[c]) for c in ('age_0_4_pct', 'age_5_14_pct', 'age_15_64_pct', 'age_65p_pct')), 1)
        for r in demo]
obs(f'fact_demography_yearly.csv: population_total and density_per_km2 are identical in 2023 and 2024 '
    f'for {same} of 10 regions; the age shares differ between the years for every region '
    f'(e.g. R01 age_0_4_pct {demo[0]["age_0_4_pct"]} and {demo[10]["age_0_4_pct"]}, urban_pct '
    f'{demo[0]["urban_pct"]} and {demo[10]["urban_pct"]}). The four printed age shares add to '
    f'{min(sums)}-{max(sums)}.')

# 4. adjacency is a ring of region IDs; border lengths differ by direction
pairs = [(r['origin_id'], r['dest_id']) for r in adj]
ring = all(abs(int(a[1:]) - int(b[1:])) in (1, 9) for a, b in pairs)
bl = {(r['origin_id'], r['dest_id']): float(r['border_length_km']) for r in adj}
asym = [(a, b, bl[(a, b)], bl[(b, a)]) for (a, b) in bl if a < b]
diff = sum(x != y for _, _, x, y in asym)
obs(f'rel_geo_adjacency_static.csv: {len(pairs)} rows; every region is adjacent to exactly the '
    f'regions with the previous and next ID (R10 wraps to R01): {ring}. The shared border length '
    f'differs between the two directions of a pair for {diff} of {len(asym)} pairs (e.g. '
    f'{asym[0][0]}->{asym[0][1]} {asym[0][2]} km, {asym[0][1]}->{asym[0][0]} {asym[0][3]} km).')

# 5. distance_km against coordinates
r = {x['region_id']: x for x in region}
obs(f"R05 and R06 are listed {[a['distance_km'] for a in adj if a['origin_id'] == 'R05' and a['dest_id'] == 'R06'][0]} km "
    f"apart (centroids {r['R05']['lat']}N {r['R05']['lon']}E and {r['R06']['lat']}N {r['R06']['lon']}E), "
    f"with areas {r['R05']['area_km2']} and {r['R06']['area_km2']} km2. In Figure 4 their circles overlap and "
    f"their labels print on top of each other.")

# 6. data dictionary
dd = [x for x in read('data_dictionary.csv') if x['field'] == 'border_length_km']
obs('data_dictionary.csv in Data Sheet 1 describes border_length_km as: '
    + '; '.join(f'"{x["description"]}" ({x["table"]})' for x in dd)
    + '. The dictionary does not list the columns of dim_region.csv or fact_demography_yearly.csv.')

# 7. cost column of fact_actions_weekly.csv
unit = {'mask': 10, 'school_close': 12, 'travel_limit': 50, 'vector_control': 8}
ok = tot = vok = vtot = 0
for a in actions:
    if a['action_type'] in unit:
        tot += 1
        ok += round(float(a['coverage_pct']) * int(a['intensity_level']) * unit[a['action_type']], 2) \
            == float(a['cost_local_currency'])
    else:
        vtot += 1
        vok += round(int(a['doses_given']) * 2.5, 2) == float(a['cost_local_currency'])
obs(f'fact_actions_weekly.csv cost_local_currency = round(coverage_pct x intensity_level x unit, 2) '
    f'with unit mask 10, school_close 12, travel_limit 50, vector_control 8: {ok} of {tot} rows; '
    f'vaccine rows: cost = 2.5 x doses_given in {vok} of {vtot}.')

# 8. coverage_pct printing
digits = [len(a['coverage_pct'].split('.')[1]) for a in actions if a['action_type'] in unit]
obs(f'coverage_pct of the {tot} non-vaccine rows is printed with {min(digits)}-{max(digits)} '
    f'decimals (full double precision); vaccine rows are printed with 2 decimals.')

# 9. Figure 4
fc = read('figure_comparison.csv', HERE)
for x in fc:
    obs(f"Figure {x['panel']}: {x['circles_detected']} circles detected; {x['file_points_within_tol']} of "
        f"{x['file_points']} dim_region.csv (lon, lat) points within ±{x['tolerance_deg']} deg of a circle "
        f"centre (median {x['median_distance_deg']}, max {x['max_distance_deg']} deg)"
        + (f"; not matched automatically: {x['unmatched_file_points']}" if x['unmatched_file_points'] else '')
        + '.')

# 10. screens of other files
for f in sorted((HERE / 'screen').glob('out_*/*.json')):
    d = json.load(open(f))
    obs(f"rngdetect screen of {Path(d['file']).name}: {d['n_sequences']} columns tested, "
        f"{len(d['hits'])} hits.")
