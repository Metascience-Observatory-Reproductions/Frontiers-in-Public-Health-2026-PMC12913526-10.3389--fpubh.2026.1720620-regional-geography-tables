"""Find where each published coverage_pct value of fact_actions_weekly.csv sits in the
NumPy seed-42 uniform stream.

For an action of type t with range [lo, hi) (mask 20-80, school_close 60-95, travel_limit
10-50, vector_control 20-70), the value is lo + (hi - lo) * u[p]. This script computes
(value - lo) / (hi - lo) for every non-vaccine row, looks it up among the first 200,000
draws of RandomState(42).random_sample(), and writes action_stream_positions.csv
(data row, action type, stream position). Vaccine rows have coverage_pct printed to two
decimals (0.01-0.48) and are not searched.

replay.py then checks that lo + (hi - lo) * u[p] equals the published value exactly.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RANGES = {'mask': (20, 80), 'school_close': (60, 95), 'travel_limit': (10, 50),
          'vector_control': (20, 70)}
N_DRAWS = 200_000

u = np.random.RandomState(42).random_sample(N_DRAWS)
lookup = {}
for i, x in enumerate(np.round(u, 12)):
    lookup.setdefault(float(x), []).append(i)

rows = list(csv.DictReader(open(HERE / 'published' / 'fact_actions_weekly.csv', encoding='utf-8')))
out, found, searched, multiple = [], 0, 0, 0
for k, r in enumerate(rows, start=1):
    t = r['action_type']
    if t not in RANGES:
        continue
    searched += 1
    lo, hi = RANGES[t]
    hits = lookup.get(round((float(r['coverage_pct']) - lo) / (hi - lo), 12), [])
    multiple += len(hits) > 1
    if hits:
        found += 1
    out.append({'data_row': k, 'region_id': r['region_id'], 'week_end_date': r['week_end_date'],
                'action_type': t, 'stream_position': hits[0] if hits else ''})

with open(HERE / 'action_stream_positions.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
pos = [o['stream_position'] for o in out if o['stream_position'] != '']
print(f'{found} of {searched} non-vaccine coverage_pct values found in the first {N_DRAWS:,} draws '
      f'({multiple} with more than one candidate position)')
print(f'positions {min(pos)}-{max(pos)}; increasing in file row order: '
      f'{all(b > a for a, b in zip(pos, pos[1:]))}')
