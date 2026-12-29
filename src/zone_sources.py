"""Download real shark map zones and save them in the zones table.

Run it with: flask --app src/app refresh-zones

Two public sources are used, and neither needs an API key:
- OBIS (https://obis.org): recorded occurrences, grouped into 1-degree squares.
  These show where a species has been recorded. They are not its official range.
- NOAA Essential Fish Habitat: "Neonate" (newborn) habitat for three of the
  species, in US Atlantic and Gulf waters only.
"""

import http.client
import json
import math
import sqlite3
import urllib.parse
import urllib.request
from datetime import date

import click
from flask.cli import with_appcontext

from db import get_db

USER_AGENT = "SharkData/1.0 (CIT 381 student project)"

OCCURRENCES = "Recorded occurrences (OBIS)"
NURSERY = "Nursery"

# The 5 is the grid size: cells about 0.04 degrees wide, much smaller than
# the 1-degree squares they are grouped into.
OBIS_URL = "https://api.obis.org/v3/occurrence/grid/5"
# Records with these OBIS quality flags are left out
OBIS_BAD_POINTS = "ON_LAND,NO_COORD,ZERO_COORD"
# OBIS never sends more cells than this, so reaching it means some are missing
OBIS_MAX_CELLS = 100_000
OBIS_SOURCE = "Ocean Biodiversity Information System (OBIS), https://obis.org"

NOAA_URL = (
    "https://services2.arcgis.com/C8EMgrsFcRFL6LrL/ArcGIS/rest/services"
    "/EFH/FeatureServer/0/query"
)
NOAA_SOURCE = (
    "NOAA Fisheries Essential Fish Habitat, Neonate life stage, Amendment 10"
    " to the 2006 Consolidated Atlantic HMS FMP (US Atlantic and Gulf only)"
)
# Scientific name in our database -> name in the NOAA data
NOAA_NAMES = {
    "Carcharodon carcharias": "White Shark",
    "Galeocerdo cuvier": "Tiger Shark",
    "Carcharhinus leucas": "Bull Shark",
}

# Same table as in schema.sql. It is repeated here because running schema.sql
# on an existing database would erase the sightings. A test checks they match.
CREATE_ZONES_TABLE = """
CREATE TABLE IF NOT EXISTS zones (
    id            INTEGER PRIMARY KEY,
    species_id    INTEGER NOT NULL,
    zone_type     TEXT NOT NULL,
    shape         TEXT NOT NULL,
    source        TEXT NOT NULL,
    downloaded_on TEXT NOT NULL,
    FOREIGN KEY (species_id) REFERENCES species (id)
)
"""


class DownloadFailed(Exception):
    """A source could not be reached or gave an answer we can't use."""


def download_features(url, params, timeout=30):
    """Download GeoJSON and return its list of features (never an empty list)."""
    request = urllib.request.Request(
        f"{url}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.load(response)
    except (OSError, http.client.HTTPException, ValueError) as error:
        raise DownloadFailed(f"download problem: {error}") from error

    # NOAA's server reports errors inside a normal-looking reply, so a missing
    # feature list counts as a failure too.
    features = data.get("features") if isinstance(data, dict) else None
    if not isinstance(features, list):
        raise DownloadFailed("the reply was not map data")
    if not features:
        raise DownloadFailed("the source returned no data")
    return features


def grid_squares(cells):
    """Group small OBIS cells into 1-degree squares, as GeoJSON polygons.

    Each cell goes in the square that contains its center. Many cells can
    share a square, so a set is used to keep each square once.
    """
    corners = set()
    for cell in cells:
        ring = cell["geometry"]["coordinates"][0]
        lons = [point[0] for point in ring]
        lats = [point[1] for point in ring]
        west = math.floor((min(lons) + max(lons)) / 2)
        south = math.floor((min(lats) + max(lats)) / 2)
        if -180 <= west < 180 and -90 <= south < 90:
            corners.add((west, south))
    return [
        {
            "type": "Polygon",
            "coordinates": [[
                [west, south], [west + 1, south], [west + 1, south + 1],
                [west, south + 1], [west, south],
            ]],
        }
        for west, south in sorted(corners)
    ]


def occurrence_shapes(scientific_name):
    """Return the 1-degree squares where OBIS has records of a species."""
    cells = download_features(OBIS_URL, {
        "scientificname": scientific_name,
        "exclude": OBIS_BAD_POINTS,
    })
    if len(cells) >= OBIS_MAX_CELLS:
        raise DownloadFailed("OBIS reached its size limit, so data is missing")
    try:
        shapes = grid_squares(cells)
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise DownloadFailed(f"unexpected OBIS data: {error!r}") from error
    if not shapes:
        raise DownloadFailed("OBIS had no usable points")
    return shapes


def nursery_shapes(scientific_name):
    """Return NOAA's Neonate habitat shapes for a species."""
    noaa_name = NOAA_NAMES[scientific_name]
    features = download_features(NOAA_URL, {
        # AHMS = Atlantic Highly Migratory Species. noaa_name comes from the
        # fixed list above, never from a user.
        "where": f"SITENAME_L='{noaa_name}' AND LIFESTAGE='Neonate'"
                 " AND TYPE='EFH' AND FMC='AHMS'",
        "outFields": "SITENAME_L,LIFESTAGE",
        "outSR": 4326,               # plain latitude/longitude
        "maxAllowableOffset": 0.01,  # simplify outlines to about 1 km
        "geometryPrecision": 4,
        "f": "geojson",
    })
    shapes = []
    try:
        for feature in features:
            found = feature["properties"]
            # Make sure NOAA sent what we asked for before trusting it
            if (found["SITENAME_L"], found["LIFESTAGE"]) != (noaa_name, "Neonate"):
                raise DownloadFailed("NOAA returned a different species or life stage")
            shape = feature["geometry"]
            if shape["type"] not in ("Polygon", "MultiPolygon") or not shape["coordinates"]:
                raise DownloadFailed("NOAA returned something that isn't an area")
            shapes.append(shape)
    except (KeyError, TypeError) as error:
        raise DownloadFailed(f"unexpected NOAA data: {error!r}") from error
    return shapes


def replace_zones(db, species_id, zone_type, shapes, source):
    """Swap one species' zones of one type for new ones.

    "with db" makes this all-or-nothing: if anything goes wrong partway,
    SQLite undoes the delete and the old zones stay.
    """
    today = date.today().isoformat()
    with db:
        db.execute(
            "DELETE FROM zones WHERE species_id = ? AND zone_type = ?",
            (species_id, zone_type),
        )
        db.executemany(
            "INSERT INTO zones (species_id, zone_type, shape, source, downloaded_on)"
            " VALUES (?, ?, ?, ?, ?)",
            [(species_id, zone_type, json.dumps(shape), source, today)
             for shape in shapes],
        )


@click.command("refresh-zones")
@with_appcontext
def refresh_zones_command():
    """Download shark zones and replace the old ones. Sightings are not touched."""
    db = get_db()
    try:
        species = db.execute(
            "SELECT id, common_name, scientific_name FROM species"
            " WHERE scientific_name IS NOT NULL ORDER BY common_name"
        ).fetchall()
    except sqlite3.OperationalError as error:
        raise click.ClickException(f"Can't read the species table: {error}")
    db.execute(CREATE_ZONES_TABLE)

    failures = 0
    for shark in species:
        name = shark["scientific_name"]
        jobs = [(OCCURRENCES, occurrence_shapes, OBIS_SOURCE)]
        if name in NOAA_NAMES:
            jobs.append((NURSERY, nursery_shapes, NOAA_SOURCE))

        for zone_type, get_shapes, source in jobs:
            label = f"{shark['common_name']} - {zone_type}"
            try:
                # Download first, so a failure happens before anything is deleted
                shapes = get_shapes(name)
            except DownloadFailed as error:
                failures += 1
                click.echo(f"{label}: FAILED, kept the old zones ({error})")
                continue
            replace_zones(db, shark["id"], zone_type, shapes, source)
            click.echo(f"{label}: {len(shapes)} zones")

    if failures:
        raise click.ClickException(f"{failures} download(s) failed. Try again later.")


def init_app(app):
    """Add the refresh-zones command to the Flask app."""
    app.cli.add_command(refresh_zones_command)
