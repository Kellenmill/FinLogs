"""Tests for the basic sighting form. Run with: python -m unittest"""

import os
import tempfile
import unittest
from datetime import date, timedelta

from app import create_app
from db import get_db, init_db


class SightingFormTests(unittest.TestCase):
    def setUp(self):
        # Use a throwaway database file so tests never touch instance/shark_data.db
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.app = create_app({"TESTING": True, "DATABASE": self.db_path})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def count_sightings(self):
        with self.app.app_context():
            return get_db().execute("SELECT COUNT(*) FROM sightings").fetchone()[0]

    def great_white_id(self):
        with self.app.app_context():
            return get_db().execute(
                "SELECT id FROM species WHERE scientific_name = ?",
                ("Carcharodon carcharias",),
            ).fetchone()[0]

    def valid_form(self, **changes):
        form = {
            "species_id": str(self.great_white_id()),
            "sighting_date": "2026-08-01",
            "location": "Monterey Bay, California",
            "est_length_m": "3.5",
            "observer": "Test Observer",
            "notes": "Test sighting.",
        }
        form.update(changes)
        return form

    def test_form_page_loads_with_species(self):
        response = self.client.get("/sightings/new")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"New Sighting", response.data)
        self.assertIn(b"Great White Shark", response.data)

    def test_list_page_shows_seed_sightings(self):
        response = self.client.get("/sightings/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Farallon Islands, California", response.data)

    def test_valid_sighting_is_saved_and_listed(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(), follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Monterey Bay, California", response.data)
        self.assertEqual(self.count_sightings(), before + 1)

    def test_optional_fields_can_be_blank(self):
        before = self.count_sightings()
        form = self.valid_form(est_length_m="", observer="", notes="")
        self.client.post("/sightings/new", data=form)
        self.assertEqual(self.count_sightings(), before + 1)
        with self.app.app_context():
            row = get_db().execute(
                "SELECT est_length_m, observer, notes FROM sightings"
                " ORDER BY id DESC LIMIT 1"
            ).fetchone()
        self.assertIsNone(row["est_length_m"])
        self.assertIsNone(row["observer"])
        self.assertIsNone(row["notes"])

    def test_length_without_leading_zero_is_saved(self):
        before = self.count_sightings()
        self.client.post("/sightings/new", data=self.valid_form(est_length_m=".5"))
        self.assertEqual(self.count_sightings(), before + 1)
        with self.app.app_context():
            row = get_db().execute(
                "SELECT est_length_m FROM sightings ORDER BY id DESC LIMIT 1"
            ).fetchone()
        self.assertEqual(row["est_length_m"], 0.5)

    def test_missing_date_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(sighting_date="")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Date is required.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_missing_location_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(location="   ")
        )
        self.assertIn(b"Location is required.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_missing_species_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(species_id="")
        )
        self.assertIn(b"Species is required.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_unknown_species_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(species_id="999")
        )
        self.assertIn(b"Species not found.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_non_numeric_length_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(est_length_m="big")
        )
        self.assertIn(b"Estimated length must be a number.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_scientific_notation_length_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(est_length_m="1e5")
        )
        self.assertIn(b"Estimated length must be a number.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_date_without_four_digit_year_saves_nothing(self):
        # Date inputs in some browsers allow years longer than 4 digits
        for bad_date in ("20260-08-01", "26-08-01"):
            with self.subTest(sighting_date=bad_date):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(sighting_date=bad_date)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    b"Date must be in YYYY-MM-DD format.", response.data
                )
                self.assertEqual(self.count_sightings(), before)

    def test_impossible_date_shows_error_and_saves_nothing(self):
        # These match YYYY-MM-DD but are not real sighting dates
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        for bad_date in ("0026-08-01", "2026-45-90", "2026-02-30", tomorrow):
            with self.subTest(sighting_date=bad_date):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(sighting_date=bad_date)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    b"Date must be a real calendar date from 1900 to today.",
                    response.data,
                )
                self.assertEqual(self.count_sightings(), before)

    def test_form_keeps_entered_values_after_error(self):
        response = self.client.post(
            "/sightings/new", data=self.valid_form(sighting_date="")
        )
        self.assertIn(b"Monterey Bay, California", response.data)


if __name__ == "__main__":
    unittest.main()
