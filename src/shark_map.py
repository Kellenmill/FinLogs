"""Map page: pick one species and see its sightings and zones on a Leaflet map."""

import json

from flask import Blueprint, abort, jsonify, render_template, request

from db import get_db
from zone_sources import NURSERY, OCCURRENCES

bp = Blueprint("map", __name__, url_prefix="/map")

# The zone types from docs/requirements.md, in the order their checkboxes are
# shown. Types with no color have no data source yet, so they are never drawn.
ZONE_TYPES = [
    {"name": OCCURRENCES, "color": "#1b6ca8",
     "note": "Squares where this species has been recorded. This is not its"
             " official range, and an empty area may just mean nobody"
             " recorded sharks there."},
    {"name": NURSERY, "color": "#d9480f",
     "note": "Habitat for newborn sharks. Covers US Atlantic and Gulf waters only."},
    {"name": "Migration routes", "color": None, "note": None},
    {"name": "Feeding areas", "color": None, "note": None},
    {"name": "Breeding zones", "color": None, "note": None},
]


def get_species_or_404(species_id):
    """Return the species row for an id from the URL, or show "Not Found"."""
    if not species_id.isdigit():
        abort(404)
    species = get_db().execute(
        "SELECT id, common_name, scientific_name FROM species WHERE id = ?",
        (species_id,),
    ).fetchone()
    if species is None:
        abort(404)
    return species


def zones_table_exists():
    """False on an older database where refresh-zones has never been run."""
    return get_db().execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'zones'"
    ).fetchone() is not None


def zone_choices(species_id):
    """Return every zone type, with its source and date if the species has it.

    "source" is None when there is no data, so the page can say so.
    """
    credits = {}
    if zones_table_exists():
        rows = get_db().execute(
            "SELECT DISTINCT zone_type, source, downloaded_on FROM zones"
            " WHERE species_id = ?",
            (species_id,),
        )
        credits = {row["zone_type"]: row for row in rows}

    choices = []
    for zone_type in ZONE_TYPES:
        credit = credits.get(zone_type["name"])
        choices.append({
            **zone_type,
            "source": credit["source"] if credit else None,
            "downloaded_on": credit["downloaded_on"] if credit else None,
        })
    return choices


@bp.route("/")
def show_map():
    """Show the map page, with the chosen species' sightings as map points.

    The species comes from the URL, like /map/?species_id=3. With no
    species chosen, the page shows an empty map and asks the user to pick one.
    """
    db = get_db()
    species = db.execute(
        "SELECT id, common_name FROM species ORDER BY common_name"
    ).fetchall()

    selected = None
    points = []
    zones = []
    missing_coordinates = 0
    species_id = request.args.get("species_id", "").strip()

    if species_id:
        selected = get_species_or_404(species_id)
        zones = zone_choices(selected["id"])

        rows = db.execute(
            "SELECT sighting_date, location, latitude, longitude, est_length_m"
            " FROM sightings WHERE species_id = ?"
            " ORDER BY sighting_date DESC",
            (species_id,),
        ).fetchall()
        for row in rows:
            # Sightings saved before Sprint 3 may have no coordinates,
            # so they can't be drawn. Count them so the page can say so.
            if row["latitude"] is None or row["longitude"] is None:
                missing_coordinates += 1
                continue
            points.append({
                "date": row["sighting_date"],
                "location": row["location"],
                "lat": row["latitude"],
                "lon": row["longitude"],
                "length_m": row["est_length_m"],
            })

    return render_template(
        "map/index.html",
        species=species,
        selected=selected,
        points=points,
        zones=zones,
        missing_coordinates=missing_coordinates,
    )


@bp.route("/zones")
def zone_shapes():
    """Return one species' zone shapes as JSON, grouped by zone type.

    map.js loads this after the page appears, because the shapes can be large.
    Example: /map/zones?species_id=3 gives {"Nursery": [shape, ...], ...}
    """
    species = get_species_or_404(request.args.get("species_id", "").strip())
    shapes = {}
    if zones_table_exists():
        rows = get_db().execute(
            "SELECT zone_type, shape FROM zones WHERE species_id = ? ORDER BY id",
            (species["id"],),
        )
        for row in rows:
            shapes.setdefault(row["zone_type"], []).append(json.loads(row["shape"]))
    return jsonify(shapes)
