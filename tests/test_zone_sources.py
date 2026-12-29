"""Tests for refresh-zones, with fake downloads. Run with: python -m pytest"""

import io
import json
import os
import sqlite3
import tempfile
import unittest
import urllib.error
import urllib.parse
from datetime import date
from unittest import mock

import zone_sources
from app import create_app
from db import get_db, init_db


def obis_cell(west, south, size=0.04):
    """A small grid cell in the same format OBIS sends."""
    east, north = west + size, south + size
    return {
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": [[
            [west, south], [east, south], [east, north], [west, north], [west, south],
        ]]},
        "properties": {"n": 5},
    }


class FakeInternet:
    """Stands in for urlopen. Answers OBIS and NOAA requests with test data."""

    def __init__(self):
        self.requests = []
        # The first two cells share a 1-degree square, so this makes 2 squares
        self.obis_reply = {"features": [
            obis_cell(-80.5, 32.5), obis_cell(-80.3, 32.7), obis_cell(10.5, -5.5),
        ]}
        self.noaa_reply = None  # None means "a correct answer"
        self.broken = None      # part of a URL that should fail

    def __call__(self, request, timeout):
        url = request.full_url
        self.requests.append(url)
        if self.broken and self.broken in url:
            raise urllib.error.URLError("no network")
        if "obis.org" in url:
            reply = self.obis_reply
        elif self.noaa_reply is not None:
            reply = self.noaa_reply
        else:
            where = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["where"][0]
            name = where.split("'")[1]
            reply = {"features": [{
                "properties": {"SITENAME_L": name, "LIFESTAGE": "Neonate"},
                "geometry": {"type": "MultiPolygon", "coordinates": [
                    [[[-80, 30], [-79, 30], [-79, 31], [-80, 30]]]]},
            }]}
        return io.BytesIO(json.dumps(reply).encode())


class GridSquareTests(unittest.TestCase):
    def corners(self, *cells):
        return [tuple(s["coordinates"][0][0]) for s in zone_sources.grid_squares(cells)]

    def test_cells_in_the_same_degree_become_one_square(self):
        self.assertEqual(self.corners(obis_cell(5.1, 5.1), obis_cell(5.8, 5.8)), [(5, 5)])

    def test_negative_coordinates_round_down(self):
        self.assertEqual(self.corners(obis_cell(-80.5, -5.5)), [(-81, -6)])

    def test_square_is_a_closed_one_degree_polygon(self):
        shape = zone_sources.grid_squares([obis_cell(5.1, 6.1)])[0]
        self.assertEqual(shape["coordinates"],
                         [[[5, 6], [6, 6], [6, 7], [5, 7], [5, 6]]])

    def test_out_of_range_cells_are_dropped(self):
        self.assertEqual(self.corners(obis_cell(200, 5), obis_cell(5, 95)), [])


class RefreshZonesTests(unittest.TestCase):
    def setUp(self):
        # Use a throwaway database file so tests never touch instance/shark_data.db
        self.db_fd, self.db_path = tempfile.mkstemp()
        self.app = create_app({"TESTING": True, "DATABASE": self.db_path})
        with self.app.app_context():
            init_db()
        self.internet = FakeInternet()
        patcher = mock.patch("zone_sources.urllib.request.urlopen", self.internet)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def refresh(self):
        return self.app.test_cli_runner().invoke(args=["refresh-zones"])

    def fill_zones(self):
        """Run a refresh that must work, so there are real zones to compare."""
        result = self.refresh()
        self.assertEqual(result.exit_code, 0, result.output)
        # 7 species with 2 squares each, plus 3 nursery shapes
        self.assertEqual(len(self.zones()), 17)

    def query(self, sql, *values):
        with self.app.app_context():
            db = get_db()
            rows = [tuple(row) for row in db.execute(sql, values).fetchall()]
            db.commit()
            return rows

    def zones(self):
        return self.query("SELECT * FROM zones ORDER BY id")

    def test_saves_zones_for_every_species(self):
        result = self.refresh()
        self.assertEqual(result.exit_code, 0, result.output)
        counts = self.query(
            "SELECT s.common_name, z.zone_type, COUNT(*) FROM zones z"
            " JOIN species s ON s.id = z.species_id GROUP BY 1, 2")
        obis = [c for c in counts if c[1] == "Recorded occurrences (OBIS)"]
        self.assertEqual(len(obis), 7)
        self.assertEqual({c[2] for c in obis}, {2})
        self.assertEqual(
            [c for c in counts if c[1] == "Nursery"],
            [("Bull Shark", "Nursery", 1), ("Great White Shark", "Nursery", 1),
             ("Tiger Shark", "Nursery", 1)])

    def test_every_zone_has_shape_source_and_date(self):
        self.fill_zones()
        for shape, source, day in self.query(
                "SELECT shape, source, downloaded_on FROM zones"):
            self.assertIn(json.loads(shape)["type"], ("Polygon", "MultiPolygon"))
            self.assertRegex(source, "OBIS|NOAA")
            self.assertEqual(day, date.today().isoformat())

    def test_asks_obis_to_leave_out_points_on_land(self):
        self.fill_zones()
        obis = [url for url in self.internet.requests if "obis.org" in url]
        self.assertEqual(len(obis), 7)
        for url in obis:
            self.assertIn("ON_LAND", url)

    def test_running_twice_replaces_instead_of_adding(self):
        self.fill_zones()
        # fill_zones() checks the total is still 17, not 34
        self.fill_zones()

    def test_creates_missing_table_and_never_changes_sightings(self):
        self.query("DROP TABLE zones")
        sightings = self.query("SELECT * FROM sightings")
        species = self.query("SELECT * FROM species")
        self.assertGreater(len(sightings), 0)
        self.assertEqual(self.refresh().exit_code, 0)
        self.assertGreater(len(self.zones()), 0)
        self.assertEqual(self.query("SELECT * FROM sightings"), sightings)
        self.assertEqual(self.query("SELECT * FROM species"), species)

    def test_table_matches_schema_sql(self):
        def layout():
            return (self.query("PRAGMA table_info(zones)"),
                    self.query("PRAGMA foreign_key_list(zones)"))
        from_schema = layout()
        self.query("DROP TABLE zones")
        self.query(zone_sources.CREATE_ZONES_TABLE)
        self.assertEqual(layout(), from_schema)

    def test_total_outage_keeps_all_old_zones(self):
        self.fill_zones()
        before = self.zones()
        self.internet.broken = "http"
        result = self.refresh()
        self.assertEqual(result.exit_code, 1)
        self.assertIn("kept the old zones", result.output)
        self.assertEqual(self.zones(), before)

    def test_one_failed_download_does_not_stop_the_others(self):
        self.internet.broken = "Galeocerdo"
        result = self.refresh()
        self.assertEqual(result.exit_code, 1)
        self.assertIn("Tiger Shark - Recorded occurrences (OBIS): FAILED", result.output)
        # 6 species with 2 squares each, plus 3 nursery shapes
        self.assertEqual(len(self.zones()), 15)

    def test_bad_obis_replies_keep_old_zones(self):
        self.fill_zones()
        before = self.query("SELECT * FROM zones WHERE zone_type LIKE 'Rec%'")
        for reply in ({"features": []}, {"error": "down"}, [], {"features": [{}]},
                      {"features": [obis_cell(200, 5)]}):
            with self.subTest(reply=reply):
                self.internet.obis_reply = reply
                self.assertEqual(self.refresh().exit_code, 1)
                self.assertEqual(
                    self.query("SELECT * FROM zones WHERE zone_type LIKE 'Rec%'"), before)

    def test_cut_off_obis_reply_keeps_old_zones(self):
        self.fill_zones()
        before = self.query("SELECT * FROM zones WHERE zone_type LIKE 'Rec%'")
        with mock.patch("zone_sources.OBIS_MAX_CELLS", 3):
            self.assertEqual(self.refresh().exit_code, 1)
        self.assertEqual(
            self.query("SELECT * FROM zones WHERE zone_type LIKE 'Rec%'"), before)

    def test_bad_noaa_replies_keep_old_zones(self):
        self.fill_zones()
        before = self.query("SELECT * FROM zones WHERE zone_type = 'Nursery'")
        adult = {"properties": {"SITENAME_L": "Bull Shark", "LIFESTAGE": "Adult"},
                 "geometry": {"type": "Polygon", "coordinates": [[[0, 0]]]}}
        for reply in ({"error": {"code": 404}}, {"features": []}, {"features": [adult]},
                      {"features": [{"properties": None, "geometry": None}]}):
            with self.subTest(reply=reply):
                self.internet.noaa_reply = reply
                self.assertEqual(self.refresh().exit_code, 1)
                self.assertEqual(
                    self.query("SELECT * FROM zones WHERE zone_type = 'Nursery'"), before)

    def test_error_while_saving_restores_old_zones(self):
        self.fill_zones()
        before = self.zones()
        with self.app.app_context():
            # None breaks the "source TEXT NOT NULL" rule after the delete ran
            with self.assertRaises(sqlite3.IntegrityError):
                zone_sources.replace_zones(
                    get_db(), 1, zone_sources.OCCURRENCES, [{"type": "Polygon"}], None)
        self.assertEqual(self.zones(), before)


if __name__ == "__main__":
    unittest.main()
