# Map data files

## land-10m.json

The world's land shapes, used by `src/ocean.py` to reject sightings that are on land.

- **What it is:** Natural Earth's 1:10m land polygons, in TopoJSON format.
- **Where it came from:** the `world-atlas` package, version 2.0.2 (<https://github.com/topojson/world-atlas>), downloaded from the npm registry in November 2026.
- **Original source:** Natural Earth (<https://www.naturalearthdata.com/>). Natural Earth data is in the public domain.
- **Package license:** world-atlas is ISC licensed, Copyright 2013-2019 Michael Bostock.

**Limit:** at this scale, coastlines are simplified (roughly to within a kilometer), so a point right at the shoreline may be counted as either land or water.
