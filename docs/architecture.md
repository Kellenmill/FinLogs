# Architecture

## Overview

Shark Data uses a simple structure with three main parts, plus one outside service:

- Client (browser pages)
- Server (Flask application)
- Data and persistence (SQLite database)
- External place lookup (OpenStreetMap Nominatim), added in Sprint 3

This document describes what is **actually built** as of Sprint 3 (the sighting form and sightings list). Parts of the original plan that are not built yet are listed under [Planned, not yet built](#planned-not-yet-built).

## Architecture sketch

```text
User
  |
  v
Client (HTML pages rendered from Jinja templates)
  |   GET /sightings/, GET /sightings/new, POST /sightings/new
  v
Server (Flask app: src/app.py + src/sightings.py blueprint)
  |                                   |
  |   SQL queries through db.py       |   place name lookup (HTTPS)
  v                                   v
Data and persistence              src/geocoder.py --> OpenStreetMap Nominatim
(SQLite: src/instance/shark_data.db)
```

## Client

The client is three HTML pages built from Jinja templates in `src/templates/`. The map page is the only page with JavaScript.

- `templates/base.html` *(new in Sprint 3)* is the shared layout: the page header, navigation, and a link to `static/style.css`. Both sighting pages extend it.
- `static/style.css` *(new in Sprint 3)* is the shared ocean-themed stylesheet.
- `templates/sightings/list.html` shows a table of all sightings (date, species, location, estimated length, observer, notes) and a link to add a sighting.
- `templates/sightings/form.html` is the new sighting form. Species is a dropdown filled from the database. The form uses basic browser checks (`required` fields, a date picker, and a pattern that only allows lengths greater than 0), shows a hint that the location can be a place name or coordinates, and shows any error messages the server sends back.

- `templates/map/index.html` *(new)* is the map page. It has a species dropdown and a box where the map is drawn. It loads Leaflet (the map library) from the unpkg CDN, with an integrity hash so the browser rejects a changed file. The server writes the chosen species' sighting points into the page as JSON.
- `static/map.js` *(new)* reads those points and draws them on a Leaflet map, with OpenStreetMap as the background. Each point has a popup with the location, date, and estimated length. Choosing a species in the dropdown reloads the page for that species and returns to the same scroll position. It then loads the zone shapes from `/map/zones`, draws each zone type as its own layer under the pins, and shows or hides a layer when its checkbox changes. If the zones can't load, it shows a message and the pins still work.

The browser checks are only for convenience. The server makes the real decision.

## Server

The server is a Flask application in the `src/` folder:

- `app.py` uses an app factory (`create_app`) that sets the database path, registers the database helpers, and registers the sightings blueprint. Tests pass their own settings, such as a temporary database and a fake place lookup.
- `db.py` opens one SQLite connection per request, turns on foreign keys, closes the connection at the end of the request, and adds the `flask init-db` command.
- `sightings.py` holds the sightings routes and the validation rules.
- `ocean.py` *(new)* has one job: say whether a point is on land. `is_on_land(latitude, longitude)` checks the point against Natural Earth's land shapes in `data/land-10m.json` (read once, then kept in memory). It works offline, so the tests use the real check. `sightings.py` calls it after the location has coordinates and rejects points on land.
- `shark_map.py` *(new)* holds the map page route. It reads the species for the dropdown and, if a species is chosen, that species' sightings that have coordinates. It also lists the five zone types from the requirements, finds which ones the species has (with source and download date), and sends the zone shapes as JSON.
- `zone_sources.py` *(new)* adds the `flask refresh-zones` command, which downloads zones and saves them in the `zones` table. It downloads each species and zone type first and only then replaces the old zones, so a failed download keeps the old ones. Web pages never call it.
- `geocoder.py` *(new in Sprint 3)* has one job: turn a place name into a latitude and longitude. Its `lookup_place(name)` function asks OpenStreetMap Nominatim and returns `(latitude, longitude)`, returns `None` if no place matches, or raises `GeocoderUnavailable` if the service can't be reached. It knows nothing about Flask or the database.

The server validates every sighting before saving it, so bad data cannot reach the database even if the browser checks are skipped:

- Species is required and must exist in the `species` table.
- Date is required, must match `YYYY-MM-DD`, and must be a real calendar date from 1900 to today.
- Location is required and must be coordinates in range or a place name that OpenStreetMap finds *(Sprint 3)*.
- Estimated length is optional, but if entered it must be a plain number greater than 0 *(Sprint 3)*.

## Routes

| Method | Route | What it does | Returns |
|---|---|---|---|
| GET | `/sightings/` | Loads all sightings joined with species names, newest date first | Sightings list page |
| GET | `/sightings/new` | Loads the species for the dropdown | Empty sighting form |
| POST | `/sightings/new` | Validates the form fields, looks up the place if needed, and saves the sighting if valid | Redirect to `/sightings/` on success, or the form again with error messages |
| GET | `/map/` | Loads the species for the dropdown | Map page asking the user to choose a species |
| GET | `/map/?species_id=<id>` | Loads that species' sightings that have coordinates, and which zone types it has | Map page with the sightings as points and the zone checkboxes, or 404 if the species doesn't exist |
| GET | `/map/zones?species_id=<id>` | Loads that species' zone shapes | JSON with a list of GeoJSON shapes for each zone type, or 404 if the species doesn't exist |

All routes return full HTML pages except `/map/zones`, which returns JSON so the page can appear before the larger shapes finish loading.

## Data

The SQLite database file is `src/instance/shark_data.db`. It is not stored in git; `flask --app src/app init-db` creates it.

- `src/schema.sql` drops and recreates the tables.
- `src/seed.sql` loads starter species and sightings.

Tables:

- `species`: one row per shark species (common name, scientific name, family, habitat, max length, diet, conservation status). Read-only so far.
- `sightings`: one row per sighting (species, date, location, latitude and longitude, estimated length, observer, notes, created time). Each sighting links to one species with a foreign key. The `latitude` and `longitude` columns are new in Sprint 3, and the starter sightings in `seed.sql` now include coordinates. Because `schema.sql` is the only way this table is made, an older database has to be rebuilt with `init-db` to get the new columns.
- `zones` *(new)*: one row per zone (species, zone type, shape as GeoJSON text, source, download date). `refresh-zones` creates this table if it is missing, so an older database does not need `init-db`, which would erase sightings. The table definition is in both `schema.sql` and `zone_sources.py`, and a test checks that they match.

Zone sources:

| Zone type | Source | What one row is |
|---|---|---|
| Recorded occurrences (OBIS) | [OBIS](https://obis.org) occurrence grid, leaving out records flagged as on land | One 1-degree square with at least one record. Not the official range. |
| Nursery | [NOAA Essential Fish Habitat layer](https://services2.arcgis.com/C8EMgrsFcRFL6LrL/ArcGIS/rest/services/EFH/FeatureServer/0), "Neonate" life stage | One species' habitat shape, with outlines simplified to about 1 km. US Atlantic and Gulf only; great white, tiger, and bull shark only. |

Neither download gives a time of year, so the `zones` table does not store one.

## Interface / API Boundary

The main boundary is between the **client (browser)** and the **Flask server**. The browser never talks to the database or to OpenStreetMap directly; every request goes through Flask.

| Action | Browser sends | Flask returns |
|---|---|---|
| View sightings | `GET /sightings/` | Sightings list page |
| Log a sighting | Form fields: species, date, location, estimated length, observer, notes | Sightings list on success, or the form again with error messages |

Sprint 3 added a second boundary, between **`sightings.py` and `geocoder.py`**:

| Caller sends | Geocoder returns |
|---|---|
| A place name (text) | `(latitude, longitude)` if found |
| | `None` if no place matches |
| | raises `GeocoderUnavailable` if OpenStreetMap can't be reached |

`sightings.py` doesn't call `lookup_place` directly. It reads the function from the app's `GEOCODER` setting, and uses `lookup_place` if no setting is given. The tests set `GEOCODER` to a fake lookup with a few known places, so they never use the internet and always give the same results.

**Why these boundaries are useful**

- All validation happens in one place on the server, so bad data can't reach the database from the browser.
- The pages can change without changing the database code, and the database can change without rewriting the pages.
- The place lookup is kept in its own file, so it could be replaced with a different service later without changing the sighting routes, and it can be swapped out in tests.

## What Changed in Sprint 3

- **Date check:** `is_real_sighting_date()` in `sightings.py` rejects dates that don't exist, dates before 1900, and future dates.
- **Location check:** `location_error()` in `sightings.py` checks the format of the location, and `geocoder.py` checks that a place name is real.
- **Coordinates saved:** `schema.sql` added `latitude` and `longitude` to `sightings`, and `sightings.py` saves them on every new sighting.
- **Length check:** lengths must be greater than 0, with the message "Estimated length must be a number greater than 0." (from peer feedback).
- **Styling:** `base.html` and `style.css` give both pages a shared layout and look. This did not change any behavior.

## Code Path: Saving a Sighting Location

This follows what happens to the location field when a user submits the sighting form (`POST /sightings/new` in `new_sighting()` in `src/sightings.py`).

1. **Read the field.** Flask reads `location` from the form and strips spaces from the ends. If it is empty, the error "Location is required." is added.
2. **Check the format.** `location_error(location)` decides what kind of text it is:
   - If it matches the `COORDINATES` pattern (two numbers with a comma between them), it checks that the latitude is from -90 to 90 and the longitude is from -180 to 180. If not, it returns the "Coordinates must have a latitude..." message.
   - Otherwise it treats the text as a place name. It needs at least two letters and only normal place-name characters (letters, numbers, spaces, and a few marks like `,` `.` `'` `-`). So `12345`, `!!!`, and `x` are rejected with the "Location must be a place name..." message.
   - If neither error applies, it returns `None`.
3. **Coordinates path.** If the text was valid coordinates, the two numbers are saved as `latitude` and `longitude`. No internet lookup happens.
4. **Place name path.** Otherwise the route gets the lookup function from `current_app.config.get("GEOCODER", lookup_place)` and calls it:
   - `lookup_place()` in `geocoder.py` builds a Nominatim search URL, sends it with a `User-Agent` that names the app (Nominatim's usage policy asks for this), and waits up to 5 seconds.
   - If Nominatim returns a match, the first result's latitude and longitude are used.
   - If it returns no matches, the route adds "Location not found. Check the spelling, or enter coordinates like 36.8, -121.9."
   - If the request fails or times out, `lookup_place()` raises `GeocoderUnavailable`, and the route adds "Couldn't check the location right now..." instead of crashing.
5. **Save or show errors.** After all fields are checked, if there are no errors, the route inserts the sighting with its `latitude` and `longitude` using a parameterized query, commits, and redirects to the list. If there are any errors, nothing is inserted, and the form is shown again with the messages and the user's entered values.

The important design choice is that the cheap format check (step 2) runs before the internet lookup (step 4). Junk input is rejected right away without calling OpenStreetMap, and coordinates never need the internet at all.

## Planned, not yet built

These parts of the Sprint 1 design are still planned for later sprints:

- **Client:** species list and search, species detail page, and an edit form for sightings.
- **Server:** editing and deleting sightings (next), searching and filtering species, and showing species details.
- **Data:** length ranges (min/max) for species.
- **Planned boundary additions:**

| Action | Browser sends | Flask returns |
|---|---|---|
| Search species | Text typed in the search bar | Matching species names (JSON) |
| View a species | Species ID in the URL | Species detail page |

Search suggestions are planned to return JSON, because JavaScript will need to update the page without reloading it.

## Open questions

- Which sources will be used for species information, and how will accuracy be checked?
- How strict should the place check be? OpenStreetMap accepts streets and businesses, not just places where sharks could be seen.
