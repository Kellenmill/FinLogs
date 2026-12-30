"""Tests for the map page. Run with: python -m pytest"""

import json
import os
import re
import tempfile
import unittest

from app import create_app
from db import get_db, init_db
from shark_map import ZONE_TYPES
from zone_sources import NURSERY, OCCURRENCES

SQUARE = {"type": "Polygon",
          "coordinates": [[[5, 6], [6, 6], [6, 7], [5, 7], [5, 6]]]}


class MapPageTests(unittest.TestCase):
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

    def species_id(self, scientific_name):
        with self.app.app_context():
            return get_db().execute(
                "SELECT id FROM species WHERE scientific_name = ?",
                (scientific_name,),
            ).fetchone()[0]

    def add_sighting(self, species_id, location, lat, lon):
        with self.app.app_context():
            db = get_db()
            db.execute(
                "INSERT INTO sightings"
                " (species_id, sighting_date, location, latitude, longitude)"
                " VALUES (?, '2026-05-01', ?, ?, ?)",
                (species_id, location, lat, lon),
            )
            db.commit()

    def points_on_page(self, response):
        """Read the sighting points the page hands to map.js."""
        match = re.search(
            rb'<script id="sighting-points" type="application/json">(.*?)</script>',
            response.data, re.DOTALL,
        )
        self.assertIsNotNone(match, "page has no sighting-points data")
        return json.loads(match.group(1))

    def test_map_page_loads_with_species_picker(self):
        response = self.client.get("/map/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Shark Map", response.data)
        self.assertIn(b"Great White Shark", response.data)
        self.assertIn(b"Choose a species to see its sightings.", response.data)
        self.assertIn(b"leaflet.js", response.data)
        self.assertEqual(self.points_on_page(response), [])

    def test_map_shows_only_the_chosen_species(self):
        great_white = self.species_id("Carcharodon carcharias")
        response = self.client.get(f"/map/?species_id={great_white}")
        self.assertEqual(response.status_code, 200)
        points = self.points_on_page(response)
        # seed.sql has one great white sighting, at the Farallon Islands
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0]["location"], "Farallon Islands, California")
        self.assertEqual((points[0]["lat"], points[0]["lon"]), (37.70, -123.05))
        self.assertIn(b"Showing 1 sighting of", response.data)

    def test_new_sighting_appears_on_map(self):
        whale = self.species_id("Rhincodon typus")
        self.add_sighting(whale, "Isla Holbox, Mexico", 21.5, -87.3)
        points = self.points_on_page(self.client.get(f"/map/?species_id={whale}"))
        self.assertEqual(len(points), 2)
        self.assertIn("Isla Holbox, Mexico", [p["location"] for p in points])

    def test_species_with_no_sightings_shows_message(self):
        tiger = self.species_id("Galeocerdo cuvier")
        response = self.client.get(f"/map/?species_id={tiger}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.points_on_page(response), [])
        self.assertIn(b"No sightings with a location yet", response.data)

    def test_sighting_without_coordinates_is_skipped(self):
        tiger = self.species_id("Galeocerdo cuvier")
        self.add_sighting(tiger, "Old sighting", None, None)
        response = self.client.get(f"/map/?species_id={tiger}")
        self.assertEqual(self.points_on_page(response), [])
        self.assertIn(b"1 older sighting", response.data)

    def test_unknown_species_is_not_found(self):
        self.assertEqual(self.client.get("/map/?species_id=999").status_code, 404)

    def test_non_number_species_is_not_found(self):
        self.assertEqual(self.client.get("/map/?species_id=abc").status_code, 404)

    def test_location_text_is_escaped_in_page(self):
        tiger = self.species_id("Galeocerdo cuvier")
        self.add_sighting(tiger, "</script><b>bad</b>", 10.0, 10.0)
        response = self.client.get(f"/map/?species_id={tiger}")
        self.assertNotIn(b"</script><b>bad</b>", response.data)
        self.assertEqual(self.points_on_page(response)[0]["location"],
                         "</script><b>bad</b>")

    # --- Zones ---

    def add_zone(self, species_id, zone_type, shape, source="Test source"):
        with self.app.app_context():
            db = get_db()
            db.execute(
                "INSERT INTO zones (species_id, zone_type, shape, source, downloaded_on)"
                " VALUES (?, ?, ?, ?, '2026-12-29')",
                (species_id, zone_type, json.dumps(shape), source),
            )
            db.commit()

    def page_text(self, url):
        """The page's text with extra spaces and line breaks squeezed out."""
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return " ".join(response.data.decode().split())

    def test_no_zone_checkboxes_until_a_species_is_chosen(self):
        self.assertNotIn('type="checkbox"', self.page_text("/map/"))

    def test_species_without_zones_shows_no_data_for_all_five_types(self):
        whale = self.species_id("Rhincodon typus")
        page = self.page_text(f"/map/?species_id={whale}")
        for name in ("Recorded occurrences (OBIS)", "Nursery", "Migration routes",
                     "Feeding areas", "Breeding zones"):
            with self.subTest(zone_type=name):
                self.assertIn(f"{name}: No data available", page)
        self.assertEqual(page.count("disabled"), 5)
        self.assertNotIn("About the zones", page)

    def test_e_atlas_link_shows_only_when_zones_are_missing(self):
        link = 'href="https://sharkrayareas.org/e-atlas/"'
        self.assertNotIn(link, self.page_text("/map/"))
        whale = self.species_id("Rhincodon typus")
        self.assertIn(link, self.page_text(f"/map/?species_id={whale}"))
        # With data for all five zone types, there is nothing to look up elsewhere
        for zone_type in ZONE_TYPES:
            self.add_zone(whale, zone_type["name"], SQUARE)
        self.assertNotIn(link, self.page_text(f"/map/?species_id={whale}"))

    def test_zone_type_with_data_is_checked_and_credited(self):
        tiger = self.species_id("Galeocerdo cuvier")
        self.add_zone(tiger, NURSERY, SQUARE, source="NOAA test source")
        page = self.page_text(f"/map/?species_id={tiger}")
        self.assertNotIn("Nursery: No data available", page)
        self.assertEqual(page.count("No data available"), 4)
        self.assertRegex(page, r'value="Nursery" data-color="#\w+" checked>')
        self.assertIn("Source: NOAA test source. Downloaded 2026-12-29.", page)

    def test_zones_json_has_only_the_chosen_species(self):
        tiger = self.species_id("Galeocerdo cuvier")
        bull = self.species_id("Carcharhinus leucas")
        self.add_zone(tiger, OCCURRENCES, SQUARE)
        self.add_zone(tiger, OCCURRENCES, SQUARE)
        self.add_zone(tiger, NURSERY, SQUARE)
        self.add_zone(bull, NURSERY, SQUARE)
        response = self.client.get(f"/map/zones?species_id={tiger}")
        self.assertEqual(response.get_json(),
                         {OCCURRENCES: [SQUARE, SQUARE], NURSERY: [SQUARE]})

    def test_zones_json_is_empty_when_species_has_none(self):
        whale = self.species_id("Rhincodon typus")
        response = self.client.get(f"/map/zones?species_id={whale}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {})

    def test_zones_json_for_a_bad_species_is_not_found(self):
        for query in ("?species_id=999", "?species_id=abc", ""):
            with self.subTest(query=query):
                self.assertEqual(self.client.get("/map/zones" + query).status_code, 404)

    def test_database_without_zones_table_still_works(self):
        with self.app.app_context():
            get_db().execute("DROP TABLE zones")
        tiger = self.species_id("Galeocerdo cuvier")
        page = self.page_text(f"/map/?species_id={tiger}")
        self.assertEqual(page.count("No data available"), 5)
        response = self.client.get(f"/map/zones?species_id={tiger}")
        self.assertEqual(response.get_json(), {})


if __name__ == "__main__":
    unittest.main()
