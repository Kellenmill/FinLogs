"""Tests for the basic sighting form. Run with: python -m unittest"""

import os
import tempfile
import unittest
from datetime import date, timedelta

from app import create_app
from db import get_db, init_db
from geocoder import GeocoderUnavailable

# Places the fake lookup knows about, so tests never use the internet
KNOWN_PLACES = {
    "Monterey Bay, California": (36.8, -121.9),
    "Isla Guadalupe": (29.0, -118.3),
    "St. John's, Newfoundland": (47.6, -52.7),
}


def fake_lookup(name):
    return KNOWN_PLACES.get(name)


def unreachable_lookup(name):
    raise GeocoderUnavailable("no network")


class SightingFormTests(unittest.TestCase):
    def setUp(self):
        # Use a throwaway database file so tests never touch instance/shark_data.db
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.app = create_app({
            "TESTING": True,
            "DATABASE": self.db_path,
            "GEOCODER": fake_lookup,
        })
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
        self.assertIn(b"Estimated length must be a number greater than 0.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_scientific_notation_length_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(est_length_m="1e5")
        )
        self.assertIn(b"Estimated length must be a number greater than 0.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_zero_or_negative_length_shows_error_and_saves_nothing(self):
        for bad_length in ("0", "0.0", ".0", "000", "-2", "-0.5"):
            with self.subTest(est_length_m=bad_length):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(est_length_m=bad_length)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    b"Estimated length must be a number greater than 0.",
                    response.data,
                )
                self.assertEqual(self.count_sightings(), before)

    def test_named_and_coordinate_locations_are_saved(self):
        for good_location in ("Monterey Bay, California", "36.8, -121.9",
                              "-33.9,18.4", "90, 180", "-60, -180"):
            with self.subTest(location=good_location):
                before = self.count_sightings()
                self.client.post(
                    "/sightings/new", data=self.valid_form(location=good_location)
                )
                self.assertEqual(self.count_sightings(), before + 1)

    def test_junk_location_shows_error_and_saves_nothing(self):
        for bad_location in ("12345", "!!!", "x", "36.8", "@@ beach ##",
                             "36.8 -121.9"):
            with self.subTest(location=bad_location):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(location=bad_location)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"Location must be a place name", response.data)
                self.assertEqual(self.count_sightings(), before)

    def test_made_up_place_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(location="Not a Real Place")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Location not found.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_lookup_outage_shows_error_and_saves_nothing(self):
        self.app.config["GEOCODER"] = unreachable_lookup
        before = self.count_sightings()
        response = self.client.post("/sightings/new", data=self.valid_form())
        self.assertIn(b"Couldn&#39;t check the location right now.", response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_coordinates_skip_the_place_lookup(self):
        self.app.config["GEOCODER"] = unreachable_lookup
        before = self.count_sightings()
        self.client.post("/sightings/new", data=self.valid_form(location="36.8, -121.9"))
        self.assertEqual(self.count_sightings(), before + 1)

    def latest_coordinates(self):
        with self.app.app_context():
            row = get_db().execute(
                "SELECT latitude, longitude FROM sightings"
                " ORDER BY id DESC LIMIT 1"
            ).fetchone()
        return row["latitude"], row["longitude"]

    def test_place_name_saves_looked_up_coordinates(self):
        self.client.post("/sightings/new", data=self.valid_form())
        self.assertEqual(self.latest_coordinates(), (36.8, -121.9))

    def test_typed_coordinates_are_saved(self):
        self.client.post("/sightings/new", data=self.valid_form(location="-33.9, 18.4"))
        self.assertEqual(self.latest_coordinates(), (-33.9, 18.4))

    def test_out_of_range_coordinates_show_error_and_save_nothing(self):
        for bad_location in ("91, 0", "-90.5, 10", "45, 181", "0, -200"):
            with self.subTest(location=bad_location):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(location=bad_location)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"Coordinates must have a latitude", response.data)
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


    def test_today_and_1900_are_accepted(self):
        for good_date in (date.today().isoformat(), "1900-01-01"):
            with self.subTest(sighting_date=good_date):
                before = self.count_sightings()
                self.client.post(
                    "/sightings/new", data=self.valid_form(sighting_date=good_date)
                )
                self.assertEqual(self.count_sightings(), before + 1)

    def test_date_before_1900_shows_error_and_saves_nothing(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new", data=self.valid_form(sighting_date="1899-12-31")
        )
        self.assertIn(
            b"Date must be a real calendar date from 1900 to today.", response.data
        )
        self.assertEqual(self.count_sightings(), before)

    def test_list_shows_blank_optional_fields_as_empty(self):
        form = self.valid_form(est_length_m="", observer="", notes="")
        response = self.client.post(
            "/sightings/new", data=form, follow_redirects=True
        )
        self.assertNotIn(b"None", response.data)

    def test_list_escapes_html_in_notes(self):
        form = self.valid_form(notes="<b>Huge</b> shark")
        response = self.client.post(
            "/sightings/new", data=form, follow_redirects=True
        )
        self.assertIn(b"&lt;b&gt;Huge&lt;/b&gt; shark", response.data)
        self.assertNotIn(b"<b>Huge</b>", response.data)

    def test_form_keeps_every_value_after_error(self):
        response = self.client.post(
            "/sightings/new",
            data=self.valid_form(location="", est_length_m="4.2",
                                 observer="Kai", notes="Near the kelp."),
        )
        selected = 'value="%d"\\s+selected' % self.great_white_id()
        self.assertRegex(response.data.decode(), selected)
        for value in (b"2026-08-01", b"4.2", b"Kai", b"Near the kelp."):
            with self.subTest(value=value):
                self.assertIn(value, response.data)

    def test_negative_corner_coordinates_are_saved(self):
        # -90, -180 is the South Pole, which is on land (Antarctica), so the
        # negative corner is checked at -60, -180 in the Southern Ocean.
        self.client.post("/sightings/new", data=self.valid_form(location="-60, -180"))
        self.assertEqual(self.latest_coordinates(), (-60.0, -180.0))

    def test_location_on_land_shows_error_and_saves_nothing(self):
        # Isla Guadalupe and St. John's are places on land (an island and a
        # city), and the coordinates are inland California and the South Pole.
        for land_location in ("Isla Guadalupe", "St. John's, Newfoundland",
                              "37.0, -120.0", "-90, -180"):
            with self.subTest(location=land_location):
                before = self.count_sightings()
                response = self.client.post(
                    "/sightings/new", data=self.valid_form(location=land_location)
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"That location is on land.", response.data)
                self.assertEqual(self.count_sightings(), before)

    def test_all_required_fields_missing_shows_every_error(self):
        before = self.count_sightings()
        response = self.client.post(
            "/sightings/new",
            data=self.valid_form(species_id="", sighting_date="", location=""),
        )
        for message in (b"Species is required.", b"Date is required.",
                        b"Location is required."):
            with self.subTest(message=message):
                self.assertIn(message, response.data)
        self.assertEqual(self.count_sightings(), before)

    def test_sql_text_in_notes_is_saved_as_plain_text(self):
        sneaky = "'); DROP TABLE sightings;--"
        self.client.post("/sightings/new", data=self.valid_form(notes=sneaky))
        with self.app.app_context():
            row = get_db().execute(
                "SELECT notes FROM sightings ORDER BY id DESC LIMIT 1"
            ).fetchone()
        self.assertEqual(row["notes"], sneaky)


if __name__ == "__main__":
    unittest.main()
