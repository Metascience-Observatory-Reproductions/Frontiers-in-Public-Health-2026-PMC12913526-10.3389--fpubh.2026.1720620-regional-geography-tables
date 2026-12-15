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

# draws 61164-66501 are used by something not reconstructed here
rs.random_sample(5338)

# fact_actions_weekly.csv, coverage_pct of every mask, school_close, travel_limit and
# vector_control row (draws 66502-69811). The draws that decide which weeks have an action
# and at what intensity are not reconstructed; the stream position of each coverage draw
# is listed instead, with the row's action type (m mask, s school_close, t travel_limit,
# v vector_control), in the file's row order.
u = rs.random_sample(3310)                   # draws 66502-69811
FIRST = 66502
RANGE = {'m': (20, 80), 's': (60, 95), 't': (10, 50), 'v': (20, 70)}
NAME = {'m': 'mask', 's': 'school_close', 't': 'travel_limit', 'v': 'vector_control'}
TYPES = {
    'R01': 'mssmmttvvvvmssvsvvmmmtsmsmmmmtmvvtvvvvsvsvsvmmvv',
    'R02': 'ssmmmmvvvsmsstvmttssmtvvtvvsssvvvtt',
    'R03': 'tssmmmmvvvtvsvsstvvvmtmtmssttmmvmvmsvssvmvm',
    'R04': 'ssmmmvvtvvtmvtmsssvmvvvmmmmsstmtvvmvsvmssmvmvmm',
    'R05': 'ttststtmmvvtvsvssvvvtmmsstmmtmvvvsmsvsvvtvtmmm',
    'R06': 'mssmvvvsvmsvsvvvvvtsstmvvvmvsvsvtsvvmmmmm',
    'R07': 'tssmmmvmvtvvvmsvsvmsvmvvmststmmmvtvsvssvvvtmtmmmm',
    'R08': 'mssmmvvvtvmssmsvmmmmtmsstmmvvvsssvmmtm',
    'R09': 'tmtmmstsmtttvmvvvsvmsvsvvmmmsstmmmvmvsvsvsvvmmmmm',
    'R10': 'ssmvmvvvmssvsvmmtmtmtmssmmmvvvsvsvsvvtmmm',}
POSITIONS = {
    'R01': [66502, 66507, 66510, 66522, 66532, 66536, 66543, 66551, 66559, 66570, 66575, 66579,
            66583, 66587, 66590, 66593, 66596, 66601, 66619, 66645, 66657, 66667, 66671, 66675,
            66676, 66684, 66690, 66702, 66706, 66714, 66719, 66722, 66727, 66732, 66739, 66744,
            66749, 66754, 66757, 66760, 66763, 66766, 66769, 66772, 66776, 66781, 66784, 66789],
    'R02': [66848, 66851, 66861, 66867, 66881, 66887, 66897, 66911, 66919, 66922, 66927, 66928,
            66932, 66938, 66948, 66954, 66960, 66990, 67006, 67009, 67027, 67043, 67050, 67055,
            67063, 67070, 67075, 67078, 67082, 67086, 67089, 67094, 67105, 67107, 67149],
    'R03': [67160, 67164, 67167, 67177, 67183, 67191, 67203, 67210, 67215, 67220, 67222, 67232,
            67241, 67244, 67247, 67251, 67257, 67261, 67266, 67271, 67275, 67312, 67315, 67321,
            67326, 67333, 67336, 67342, 67359, 67368, 67374, 67380, 67387, 67396, 67400, 67407,
            67410, 67413, 67417, 67420, 67427, 67436, 67475],
    'R04': [67494, 67497, 67505, 67509, 67517, 67538, 67543, 67545, 67552, 67557, 67559, 67562,
            67565, 67570, 67576, 67577, 67581, 67585, 67588, 67592, 67595, 67600, 67605, 67620,
            67653, 67657, 67663, 67670, 67673, 67685, 67700, 67714, 67721, 67726, 67730, 67736,
            67742, 67745, 67749, 67750, 67754, 67759, 67762, 67769, 67772, 67779, 67813],
    'R05': [67828, 67831, 67837, 67839, 67841, 67849, 67870, 67880, 67888, 67891, 67902, 67904,
            67908, 67911, 67914, 67917, 67921, 67924, 67932, 67937, 67947, 67950, 67979, 67999,
            68002, 68004, 68011, 68021, 68025, 68036, 68057, 68062, 68067, 68073, 68078, 68079,
            68082, 68085, 68088, 68093, 68095, 68099, 68127, 68136, 68151, 68155],
    'R06': [68169, 68170, 68173, 68189, 68213, 68218, 68235, 68238, 68241, 68245, 68246, 68249,
            68252, 68255, 68260, 68265, 68270, 68275, 68291, 68330, 68333, 68335, 68362, 68371,
            68376, 68387, 68397, 68400, 68403, 68406, 68409, 68412, 68414, 68416, 68422, 68433,
            68445, 68453, 68470, 68475, 68482],
    'R07': [68496, 68500, 68503, 68517, 68527, 68539, 68544, 68548, 68551, 68556, 68566, 68571,
            68576, 68580, 68581, 68584, 68587, 68590, 68594, 68595, 68598, 68602, 68605, 68610,
            68671, 68672, 68674, 68676, 68680, 68699, 68703, 68721, 68730, 68738, 68742, 68745,
            68748, 68751, 68755, 68761, 68769, 68774, 68781, 68787, 68799, 68814, 68819, 68823,
            68827],
    'R08': [68839, 68844, 68847, 68877, 68881, 68889, 68900, 68905, 68907, 68911, 68915, 68919,
            68923, 68928, 68929, 68935, 68950, 68970, 68975, 68986, 69001, 69006, 69009, 69012,
            69018, 69027, 69039, 69061, 69069, 69074, 69080, 69084, 69088, 69091, 69104, 69117,
            69126, 69132],
    'R09': [69157, 69162, 69164, 69167, 69171, 69174, 69176, 69178, 69188, 69192, 69201, 69208,
            69221, 69228, 69231, 69236, 69241, 69250, 69253, 69257, 69258, 69261, 69264, 69270,
            69278, 69290, 69330, 69336, 69341, 69344, 69354, 69365, 69375, 69389, 69392, 69402,
            69408, 69414, 69417, 69420, 69423, 69426, 69429, 69443, 69449, 69454, 69459, 69490,
            69494],
    'R10': [69509, 69512, 69546, 69555, 69559, 69562, 69567, 69572, 69579, 69583, 69587, 69590,
            69593, 69596, 69600, 69605, 69611, 69625, 69646, 69659, 69661, 69666, 69675, 69678,
            69696, 69702, 69706, 69731, 69736, 69741, 69747, 69750, 69753, 69756, 69759, 69762,
            69770, 69786, 69795, 69800, 69811],}
with open('generated/fact_actions_weekly_coverage.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['region_id', 'action_type', 'stream_position', 'coverage_pct'])
    for region in regions:
        for t, p in zip(TYPES[region], POSITIONS[region]):
            lo, hi = RANGE[t]
            coverage = lo + (hi - lo) * u[p - FIRST]
            w.writerow([region, NAME[t], p, repr(float(coverage))])
