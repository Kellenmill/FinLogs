"""Map page: pick one species and see its sightings on a Leaflet map."""

from flask import Blueprint, abort, render_template, request

from db import get_db

bp = Blueprint("map", __name__, url_prefix="/map")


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
    missing_coordinates = 0
    species_id = request.args.get("species_id", "").strip()

    if species_id:
        if not species_id.isdigit():
            abort(404)
        selected = db.execute(
            "SELECT id, common_name, scientific_name FROM species WHERE id = ?",
            (species_id,),
        ).fetchone()
        if selected is None:
            abort(404)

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
        missing_coordinates=missing_coordinates,
    )
