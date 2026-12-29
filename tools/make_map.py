#!/usr/bin/env python3
"""Draw site/assets/images/map.svg from Natural Earth land outlines (public domain).

Only needed if the map's area changes. Usage: python3 tools/make_map.py ne_50m_land.geojson
Source: https://github.com/nvkelso/natural-earth-vector (geojson/ne_50m_land.geojson)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 900, 634
BOUNDS = json.loads((ROOT / "content/places.json").read_text())["bounds"]
LON0, LON1, LAT0, LAT1 = (BOUNDS[k] for k in ("west", "east", "south", "north"))


def clip(ring, axis, limit, keep_greater):
    """Clip a ring against one edge of the map (Sutherland-Hodgman)."""
    out = []
    inside = lambda p: p[axis] >= limit if keep_greater else p[axis] <= limit
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if inside(a):
            out.append(a)
        if inside(a) != inside(b):
            t = (limit - a[axis]) / (b[axis] - a[axis])
            out.append([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])])
    return out


paths = []
for feature in json.loads(Path(sys.argv[1]).read_text())["features"]:
    geo = feature["geometry"]
    polygons = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
    for polygon in polygons:
        for ring in polygon:
            ring = [p[:2] for p in ring]
            for edge in ((0, LON0, True), (0, LON1, False), (1, LAT0, True), (1, LAT1, False)):
                ring = clip(ring, *edge) if ring else ring
            points = []
            for lon, lat in ring:
                x = (lon - LON0) / (LON1 - LON0) * W
                y = (LAT1 - lat) / (LAT1 - LAT0) * H
                if not points or abs(x - points[-1][0]) + abs(y - points[-1][1]) > 1.6:
                    points.append((x, y))
            if len(points) > 3:
                paths.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
       f'<path fill="#d9d5c4" stroke="#b9b49f" stroke-width=".8" fill-rule="evenodd" d="{"".join(paths)}"/></svg>\n')
(ROOT / "site/assets/images/map.svg").write_text(svg)
print(f"map.svg: {len(paths)} shapes, {len(svg) // 1024} KB")
