"""Check whether a point is on land, using the Natural Earth land map.

The land map is data/land-10m.json, a TopoJSON copy of Natural Earth's
1:10m land polygons (public domain, from the world-atlas package). It is
stored in the repo, so this check works offline and never calls a service.
"""

import json
import os

LAND_FILE = os.path.join(os.path.dirname(__file__), "data", "land-10m.json")

# Filled in the first time is_on_land() runs, then reused
_land_shapes = None


def _load_land_shapes():
    """Read the TopoJSON file and turn it into a list of land shapes.

    TopoJSON saves space by storing each border line ("arc") once, as
    whole-number steps from the previous point. This rebuilds real
    longitude/latitude points from those steps. Each shape is
    (bounding box, outer ring, holes), and a ring is a list of (lon, lat).
    """
    with open(LAND_FILE, encoding="utf-8") as f:
        topo = json.load(f)
    scale_x, scale_y = topo["transform"]["scale"]
    shift_x, shift_y = topo["transform"]["translate"]

    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        points = []
        for step_x, step_y in arc:
            x += step_x
            y += step_y
            points.append((x * scale_x + shift_x, y * scale_y + shift_y))
        arcs.append(points)

    def build_ring(arc_numbers):
        ring = []
        for number in arc_numbers:
            # A negative number means "use arc ~number, backwards"
            points = arcs[number] if number >= 0 else arcs[~number][::-1]
            ring.extend(points if not ring else points[1:])
        lons = [lon for lon, _ in ring]
        lowest_lat = min(lat for _, lat in ring)
        if max(lons) - min(lons) > 359 and lowest_lat < -60:
            # Antarctica's outline goes all the way around the South Pole,
            # so close it along the bottom of the map to make it a normal shape.
            if ring[-1][0] > 0:
                ring += [(180, -90), (-180, -90)]
            else:
                ring += [(-180, -90), (180, -90)]
        elif max(lons) - min(lons) > 359:
            # A shape that crosses the 180° line (like far-east Russia) jumps
            # from 180 to -180. Shift those points by 360 so the outline is
            # continuous; is_on_land() then also tries the point shifted by 360.
            unwrapped = [ring[0]]
            for lon, lat in ring[1:]:
                previous_lon = unwrapped[-1][0]
                while lon - previous_lon > 180:
                    lon -= 360
                while lon - previous_lon < -180:
                    lon += 360
                unwrapped.append((lon, lat))
            ring = unwrapped
        return ring

    shapes = []
    for geometry in topo["objects"]["land"]["geometries"]:
        polygons = geometry["arcs"]
        if geometry["type"] == "Polygon":
            polygons = [polygons]
        for polygon in polygons:
            outer, *holes = [build_ring(r) for r in polygon]
            lons = [lon for lon, _ in outer]
            lats = [lat for _, lat in outer]
            box = (min(lons), min(lats), max(lons), max(lats))
            shapes.append((box, outer, holes))
    return shapes


def _inside_ring(ring, lon, lat):
    """Ray casting: draw a line from the point to the east and count how
    many times it crosses the ring's edges. An odd count means inside."""
    inside = False
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[i - 1]
        if (y1 > lat) != (y2 > lat):
            cross_x = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < cross_x:
                inside = not inside
    return inside


def is_on_land(latitude, longitude):
    """Return True if the point is on land, or False if it is in the water."""
    global _land_shapes
    if _land_shapes is None:
        _land_shapes = _load_land_shapes()
    for (min_lon, min_lat, max_lon, max_lat), outer, holes in _land_shapes:
        if not min_lat <= latitude <= max_lat:
            continue
        # The same spot can be written as longitude, longitude + 360,
        # or longitude - 360, which matters for shapes that cross 180°.
        for lon in (longitude, longitude + 360, longitude - 360):
            # Skip shapes whose bounding box doesn't contain the point (fast)
            if not min_lon <= lon <= max_lon:
                continue
            if _inside_ring(outer, lon, latitude) and not any(
                _inside_ring(hole, lon, latitude) for hole in holes
            ):
                return True
    return False
