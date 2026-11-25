"""Tests for the land check in ocean.py. Run with: python -m pytest"""

import unittest

from ocean import is_on_land


class LandCheckTests(unittest.TestCase):
    def test_points_in_the_water(self):
        for name, lat, lon in [
            ("Monterey Bay", 36.8, -121.9),
            ("off the Farallon Islands", 37.70, -123.05),
            ("off Ningaloo Reef", -22.60, 113.55),
            ("off Bimini", 25.73, -79.32),
            ("Mount's Bay, Cornwall", 50.05, -5.45),
            ("middle of the Atlantic", 0.0, -30.0),
            ("North Pole (Arctic Ocean)", 90.0, 180.0),
            ("Southern Ocean", -60.0, -180.0),
        ]:
            with self.subTest(place=name):
                self.assertFalse(is_on_land(lat, lon))

    def test_points_on_land(self):
        for name, lat, lon in [
            ("Truro, Cornwall", 50.27, -5.05),
            ("Kansas", 40.0, -100.0),
            ("Rome", 41.9, 12.5),
            ("central Australia", -25.0, 135.0),
            ("Antarctica / South Pole", -90.0, -180.0),
            ("far-east Russia, west of 180°", 67.3, 179.0),
            ("far-east Russia, east of 180°", 67.0, -175.0),
        ]:
            with self.subTest(place=name):
                self.assertTrue(is_on_land(lat, lon))


if __name__ == "__main__":
    unittest.main()
