"""Sighting routes: list sightings and add a new one (basic first version)."""

import re
from datetime import date

from flask import Blueprint, redirect, render_template, request, url_for

from db import get_db

bp = Blueprint("sightings", __name__, url_prefix="/sightings")


def is_real_sighting_date(text):
    """Return True if a YYYY-MM-DD string is a real date from 1900 to today."""
    try:
        sighting_date = date.fromisoformat(text)
    except ValueError:
        # Not a real calendar date, such as 2026-45-90 or 2026-02-30
        return False
    return date(1900, 1, 1) <= sighting_date <= date.today()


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
        if est_length_m:
            if re.fullmatch(r"\d*\.?\d+", est_length_m):
                est_length_m = float(est_length_m)
            else:
                errors.append("Estimated length must be a number.")

        if not errors:
            db.execute(
                "INSERT INTO sightings"
                " (species_id, sighting_date, location, est_length_m, observer, notes)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (species_id, sighting_date, location,
                 est_length_m or None, observer or None, notes or None),
            )
            db.commit()
            return redirect(url_for("sightings.list_sightings"))

    return render_template("sightings/form.html", species=species, errors=errors)
