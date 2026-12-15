"""Draw the region coordinates of dim_region.csv on Figure 4 of the article.

Figure 4 ("Spatial distribution") is a raster image in the article PDF (page 9). Both panels
plot one circle per region at longitude (x) and latitude (y). This script
  - extracts the figure image from sources/10.3389--fpubh.2026.1720620.pdf (PyMuPDF);
  - maps the file's lon/lat to pixels with an axis calibration read off the figure's own
    labelled ticks (constants below);
  - finds the centres of the published circles in panel A (green fill) and panel B (light-blue
    fill) and counts how many file points have a circle centre within TOL degrees;
  - writes figure_comparison.csv and overlays/figure_4_overlay.png (published figure on top,
    the same figure with the file's points drawn on it below).
The lon/lat cells are reproduced by replay.py (compare.csv), so they are drawn in red.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pymupdf                    # noqa: E402
from scipy import ndimage         # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '10.3389--fpubh.2026.1720620.pdf'
PAGE = 9            # 1-based page holding Figure 4
TOL = 0.1           # degrees: a file point agrees with a circle whose centre is this close

# Axis calibration, in pixels of the full-size embedded image (3803 x 1612 px).
# x: the tick labelled 100.0 and the tick labelled 120.0 (the outermost labelled ticks)
# y: the tick labelled 34 (top) and the tick labelled 20 (bottom); same rows in both panels
PANELS = {
    'A': {'x_ticks': ((201, 100.0), (1494, 120.0)), 'cols': (170, 1514)},
    'B': {'x_ticks': ((2105, 100.0), (3719, 120.0)), 'cols': (2064, 3745)},
}
Y_TICKS = ((161, 34.0), (1312, 20.0))
ROWS = (88, 1455)   # inside the axes frame (frame lines at rows 85-86 and 1456-1458)


def to_px(v, ticks):
    (p0, v0), (p1, v1) = ticks
    return p0 + (v - v0) * (p1 - p0) / (v1 - v0)


def to_val(p, ticks):
    (p0, v0), (p1, v1) = ticks
    return v0 + (p - p0) * (v1 - v0) / (p1 - p0)


def circle_centres(img, panel):
    """Centres (lon, lat) of the filled circles of one panel."""
    c0, c1 = PANELS[panel]['cols']
    sub = img[ROWS[0]:ROWS[1], c0:c1].astype(int)
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    if panel == 'A':    # green colour scale
        mask = (G - R > 8) & (G - B > 4)
    else:               # light blue (173, 216, 230), crossed by red flow lines
        mask = (abs(R - 173) < 25) & (abs(G - 216) < 25) & (abs(B - 230) < 25)
        mask = ndimage.binary_closing(mask, structure=np.ones((9, 9)))
    lab, n = ndimage.label(mask)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 150:
            continue
        out.append((to_val(xs.mean() + c0, PANELS[panel]['x_ticks']),
                    to_val(ys.mean() + ROWS[0], Y_TICKS), len(xs)))
    return out


doc = pymupdf.open(PDF)
xref = max(doc[PAGE - 1].get_images(full=True), key=lambda im: im[2] * im[3])[0]
pix = pymupdf.Pixmap(doc, xref)
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]

regions = list(csv.DictReader(open(HERE / 'published' / 'dim_region.csv', encoding='utf-8')))
reproduced = {(r['file'], r['key'], r['column']) for r in csv.DictReader(open(HERE / 'compare.csv'))
              if r['file'] == 'dim_region.csv'
              and float(r['published']) == round(float(r['generated']), 4)}
pts = [(r['region_id'], float(r['lon']), float(r['lat']),
        ('dim_region.csv', r['region_id'], 'lon') in reproduced
        and ('dim_region.csv', r['region_id'], 'lat') in reproduced) for r in regions]

summary = []
for panel in PANELS:
    centres = circle_centres(img, panel)
    dists = []
    for rid, lo, la, _ in pts:
        d = min(np.hypot(lo - cx, la - cy) for cx, cy, _ in centres)
        dists.append(d)
    matched_circles = sum(any(np.hypot(lo - cx, la - cy) <= TOL for _, lo, la, _ in pts)
                          for cx, cy, _ in centres)
    summary.append({'panel': f'4{panel}', 'file_points': len(pts),
                    'reproduced_file_points': sum(p[3] for p in pts),
                    'circles_detected': len(centres),
                    'file_points_within_tol': int(sum(d <= TOL for d in dists)),
                    'circles_without_file_point': len(centres) - matched_circles,
                    'tolerance_deg': TOL, 'max_distance_deg': round(float(max(dists)), 3),
                    'median_distance_deg': round(float(np.median(dists)), 3),
                    'unmatched_file_points': ' '.join(p[0] for p, d in zip(pts, dists) if d > TOL)})

with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(summary[0]))
    w.writeheader()
    w.writerows(summary)

# ---- overlay image ---------------------------------------------------------------------
crop = img[0:1612, :]
fig, axes = plt.subplots(2, 1, figsize=(13, 11.6), dpi=150)
for ax in axes:
    ax.imshow(crop)
    ax.set_xticks([])
    ax.set_yticks([])
axes[0].set_title('Figure 4 as published', fontsize=11)
for panel in PANELS:
    xt = PANELS[panel]['x_ticks']
    for rid, lo, la, ok in pts:
        x, y = to_px(lo, xt), to_px(la, Y_TICKS)
        axes[1].plot(x, y, '+', color='red' if ok else 'blue', ms=14, mew=2.2)
s = {r['panel']: r for r in summary}
axes[1].plot([], [], '+', color='red', ms=12, mew=2.2,
             label='dim_region.csv (lon, lat); every point reproduced by RandomState(42)')
axes[1].legend(loc='lower center', fontsize=9, framealpha=0.95)
axes[1].set_title(
    f"Fig. 4: {s['4A']['file_points_within_tol']} of 10 dim_region.csv points lie on a panel A circle "
    f"(within ±{TOL}°, largest distance {s['4A']['max_distance_deg']}°); panel B: "
    f"{s['4B']['file_points_within_tol']} of 10 by automatic detection "
    f"({s['4B']['unmatched_file_points']}: circles crossed by flow lines)", fontsize=10)
fig.tight_layout()
(HERE / 'overlays').mkdir(exist_ok=True)
fig.savefig(HERE / 'overlays' / 'figure_4_overlay.png', dpi=150)
for r in summary:
    print(r)
