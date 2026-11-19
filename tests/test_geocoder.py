"""Tests for the real place lookup, with the network mocked. Run with: python -m unittest"""

import io
import json
import unittest
import urllib.error
from unittest import mock

from geocoder import GeocoderUnavailable, lookup_place


def fake_response(results):
    """Stand in for what urlopen returns: a file-like object holding JSON."""
    return io.BytesIO(json.dumps(results).encode())


class LookupPlaceTests(unittest.TestCase):
    @mock.patch("geocoder.urllib.request.urlopen")
    def test_found_place_returns_coordinates(self, urlopen):
        urlopen.return_value = fake_response([{"lat": "36.8", "lon": "-121.9"}])
        self.assertEqual(lookup_place("Monterey Bay"), (36.8, -121.9))

    @mock.patch("geocoder.urllib.request.urlopen")
    def test_no_results_returns_none(self, urlopen):
        urlopen.return_value = fake_response([])
        self.assertIsNone(lookup_place("Not a Real Place"))

    @mock.patch("geocoder.urllib.request.urlopen")
    def test_request_sends_place_name_and_user_agent(self, urlopen):
        urlopen.return_value = fake_response([])
        lookup_place("Isla Guadalupe")
        request = urlopen.call_args[0][0]
        self.assertIn("q=Isla+Guadalupe", request.full_url)
        self.assertIn("SharkData", request.get_header("User-agent"))

    @mock.patch("geocoder.urllib.request.urlopen")
    def test_network_problems_raise_unavailable(self, urlopen):
        for problem in (urllib.error.URLError("no network"), TimeoutError()):
            with self.subTest(problem=problem):
                urlopen.side_effect = problem
                with self.assertRaises(GeocoderUnavailable):
                    lookup_place("Monterey Bay")

    @mock.patch("geocoder.urllib.request.urlopen")
    def test_bad_json_raises_unavailable(self, urlopen):
        urlopen.return_value = io.BytesIO(b"<html>Service down</html>")
        with self.assertRaises(GeocoderUnavailable):
            lookup_place("Monterey Bay")

    @mock.patch("geocoder.urllib.request.urlopen")
    def test_result_without_coordinates_raises_unavailable(self, urlopen):
        # Fails today: lookup_place raises KeyError, which the form doesn't catch
        urlopen.return_value = fake_response([{"display_name": "Somewhere"}])
        with self.assertRaises(GeocoderUnavailable):
            lookup_place("Monterey Bay")


if __name__ == "__main__":
    unittest.main()
