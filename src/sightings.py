"""Sighting routes: list sightings and add a new one (basic first version)."""

import re
from datetime import date

from flask import (Blueprint, current_app, redirect, render_template,
                   request, url_for)

from db import get_db
from geocoder import GeocoderUnavailable, lookup_place
from ocean import is_on_land

bp = Blueprint("sightings", __name__, url_prefix="/sightings")


def is_real_sighting_date(text):
    """Return True if a YYYY-MM-DD string is a real date from 1900 to today."""
    try:
        sighting_date = date.fromisoformat(text)
    except ValueError:
        # Not a real calendar date, such as 2026-45-90 or 2026-02-30
        return False
    return date(1900, 1, 1) <= sighting_date <= date.today()


COORDINATES = re.compile(r"(-?\d{1,3}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)")
PLACE_NAME = re.compile(r"[^\W_][\w\s,.'()/°-]*")


def location_error(text):
    """Return an error message for a location, or None if it looks real.

    A location is either "lat, lon" coordinates, such as 36.8, -121.9,
    or a place name with at least two letters, such as Monterey Bay.
    """
    match = COORDINATES.fullmatch(text)
    if match:
        lat, lon = float(match.group(1)), float(match.group(2))
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            return None
        return ("Coordinates must have a latitude from -90 to 90"
                " and a longitude from -180 to 180.")
    letters = sum(ch.isalpha() for ch in text)
    if letters >= 2 and PLACE_NAME.fullmatch(text):
        return None
    return ("Location must be a place name (like Monterey Bay, California)"
            " or coordinates (like 36.8, -121.9).")


@bp.route("/")
def list_sightings():
    """Show all sightings, newest sighting date first."""
    sightings = get_db().execute(
        "SELECT s.id, s.sighting_date, s.location, s.est_length_m, s.observer,"
        " s.notes, sp.common_name"
        " FROM sightings s JOIN species sp ON s.species_id = sp.id"
        " ORDER BY s.sighting_date DESC"
    ).fetchall()
    return render_template("sightings/list.html", sightings=sightings)


@bp.route("/new", methods=("GET", "POST"))
def new_sighting():
    """Show the sighting form, and save the sighting when it is submitted."""
    db = get_db()
    species = db.execute(
        "SELECT id, common_name FROM species ORDER BY common_name"
    ).fetchall()

    errors = []
    if request.method == "POST":
        species_id = request.form.get("species_id", "").strip()
        sighting_date = request.form.get("sighting_date", "").strip()
        location = request.form.get("location", "").strip()
        est_length_m = request.form.get("est_length_m", "").strip()
        observer = request.form.get("observer", "").strip()
        notes = request.form.get("notes", "").strip()
        latitude = longitude = None

        if not species_id:
            errors.append("Species is required.")
        elif db.execute(
            "SELECT 1 FROM species WHERE id = ?", (species_id,)
        ).fetchone() is None:
            errors.append("Species not found.")
        if not sighting_date:
            errors.append("Date is required.")
        elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sighting_date):
            errors.append("Date must be in YYYY-MM-DD format.")
        elif not is_real_sighting_date(sighting_date):
            errors.append(
                "Date must be a real calendar date from 1900 to today."
            )
        if not location:
            errors.append("Location is required.")
        elif location_error(location):
            errors.append(location_error(location))
        elif COORDINATES.fullmatch(location):
            latitude, longitude = (
                float(n) for n in COORDINATES.fullmatch(location).groups()
            )
        else:
            # Make sure the place name is a real place. Tests swap in a
            # fake lookup through the GEOCODER setting so they stay offline.
            find_place = current_app.config.get("GEOCODER", lookup_place)
            try:
                place = find_place(location)
                if place is None:
                    errors.append(
                        "Location not found. Check the spelling, or enter"
                        " coordinates like 36.8, -121.9."
                    )
                else:
                    latitude, longitude = place
            except GeocoderUnavailable:
                errors.append(
                    "Couldn't check the location right now. Try again,"
                    " or enter coordinates like 36.8, -121.9."
                )
        # Sharks live in water, so a point on land can't be a real sighting.
        # A town or island name finds a point on land, so the message asks
        # for coordinates in the water instead.
        if latitude is not None and is_on_land(latitude, longitude):
            errors.append(
                "That location is on land. Enter where the shark was seen"
                " in the water, such as coordinates like 36.8, -121.9."
            )
        if est_length_m:
            if (re.fullmatch(r"\d*\.?\d+", est_length_m)
                    and float(est_length_m) > 0):
                est_length_m = float(est_length_m)
            else:
                errors.append(
                    "Estimated length must be a number greater than 0."
                )

        if not errors:
            db.execute(
                "INSERT INTO sightings"
                " (species_id, sighting_date, location, latitude, longitude,"
                " est_length_m, observer, notes)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (species_id, sighting_date, location, latitude, longitude,
                 est_length_m or None, observer or None, notes or None),
            )
            db.commit()
            return redirect(url_for("sightings.list_sightings"))

    return render_template("sightings/form.html", species=species, errors=errors)
