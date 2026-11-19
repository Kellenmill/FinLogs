"""Look up place names with OpenStreetMap's free Nominatim service.

Nominatim's usage policy asks for a User-Agent that names the app and at
most one request per second, which a single sighting form easily meets.
https://operations.osmfoundation.org/policies/nominatim/
"""

import json
import urllib.error
import urllib.parse
import urllib.request

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SharkData/1.0 (CIT 381 student project)"


class GeocoderUnavailable(Exception):
    """The lookup service could not be reached or gave a bad answer."""


def lookup_place(name, timeout=5):
    """Return (latitude, longitude) for a place name, or None if not found.

    Raises GeocoderUnavailable when the service can't be reached.
    """
    query = urllib.parse.urlencode({"q": name, "format": "json", "limit": 1})
    request = urllib.request.Request(
        f"{NOMINATIM_URL}?{query}", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            results = json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise GeocoderUnavailable(str(error)) from error
    if not results:
        return None
    try:
        return float(results[0]["lat"]), float(results[0]["lon"])
    except (KeyError, IndexError, TypeError, ValueError) as error:
        # The service answered, but not with the coordinates we expected
        raise GeocoderUnavailable(f"unexpected response: {error!r}") from error
