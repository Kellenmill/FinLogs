# FinLogs

**Shark sightings and habitat zones on a map.**

FinLogs is a web app for marine biologists and researchers to search shark species, view a map of where sharks live, and record their own shark sightings.

It is built with Python, Flask, and SQLite. It began as a project for CIT 381: AI Software Engineering I, where it was called Shark Data.

## Current Capability

The app currently covers one feature slice that connects a client, a server, and a database: **logging and listing shark sightings**. A user fills out a sighting form in the browser, Flask checks the input, and valid sightings are saved to SQLite and shown on a sightings list. The app also has a shark data map page. It shows an interactive world map with the chosen species' saved sightings as markers and its zones as colored areas, with a checkbox to turn each zone type on or off. The zones are recorded occurrences from OBIS and nursery habitat from NOAA, downloaded with the `refresh-zones` command.

## Dependencies

- Python 3
- The packages in `requirements.txt`: Flask (and the packages it needs) and pytest
- An internet connection when a sighting is logged with a place name, because the place lookup calls OpenStreetMap Nominatim. Coordinates work without internet, and the automated tests use a fake lookup so they never need internet.

No API key is needed.

## How to Run

These steps assume Python 3 is installed. Run them from the main project folder.

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create the database and load the starter species and sightings. The database file is not stored in the repository, so this step is required on a fresh clone. **Sprint 3 added latitude and longitude columns, so a database made before Sprint 3 must be rebuilt with this command.** Running it again deletes all sightings and reloads the starter data.

   ```bash
   flask --app src/app init-db
   ```

4. Start the app:

   ```bash
   flask --app src/app run
   ```

5. Open <http://localhost:5000/sightings/> in a browser. (There is no home page yet, so `http://localhost:5000/` shows "Not Found".)

To download the map zones (optional, needs internet):

```bash
flask --app src/app refresh-zones
```

This works on an existing database. It creates the `zones` table if it is missing, replaces only zone data, and never changes sightings. If a download fails, the old zones are kept.

To run the automated tests:

```bash
python -m pytest -v
```

## Expected Behavior

- `/sightings/` shows a table of all recorded sightings, newest date first, including the starter sightings from `seed.sql`.
- The **Add a sighting** link opens a form with species, date, location, estimated length, observer, and notes. Species, date, and location are required.
- Submitting a valid sighting saves it and returns to the sightings list, where the new sighting appears.
- Submitting an invalid sighting saves nothing and shows the form again with a message explaining what to fix. Examples: a missing location, an impossible date such as `2026-02-30`, a future date, a length of `0` or `-3`, a made-up place name, or coordinates out of range such as `91, 0`.
- `/map/` shows a species dropdown. Choosing a species shows its sightings and zones, a checkbox for each zone type, and the source and download date of the zones. Zone types without data say "No data available".
- Sightings stay saved after the app is stopped and started again.

## Known Limitations

- Sightings cannot be edited or deleted yet.
- There is no species search or species detail page yet. Species are picked from a dropdown.
- The place lookup is only tested with a fake lookup service, never the real OpenStreetMap service.
- Logging a sighting with a place name needs internet. If OpenStreetMap can't be reached, the form asks the user to try again or enter coordinates.
- The place lookup accepts anything OpenStreetMap recognizes, so some names that don't seem like real places (for example, a street or business name) are still accepted.
- A database made before Sprint 3 must be rebuilt with `init-db`, which deletes existing sightings.
- Species lengths are stored as a single maximum length, not a range.
- There is no data source yet for migration routes, feeding areas, or breeding zones, so the map shows "No data available" for them and links to the [ISRA e-Atlas](https://sharkrayareas.org/e-atlas/), where experts have mapped areas like these for some sharks.
- OBIS zones show where a species has been recorded, not its official range. Empty areas may just mean nobody recorded sharks there.
- Records that OBIS flags as on land are left out. For bull sharks that was about 40% of records in December 2026, and some may be real sharks in rivers or estuaries.
- Nursery zones cover only US Atlantic and Gulf waters, and only great white, tiger, and bull sharks. Nursery areas elsewhere, such as California, are not included.

## Current Sprint Status

Sprint 1 is complete. It defined the project vision, requirements, architecture, and AI-use records, and added starter code for the Flask app and SQLite database.

Sprint 2 is complete. It added the sighting form and sightings list, server-side validation, and automated tests (13 passing), along with manual verification and an AI implementation review.

Sprint 3 is complete. The sighting form now rejects impossible dates, checks that a location is a real place or valid coordinates, and saves its latitude and longitude. In response to peer feedback, lengths of 0 or less are rejected with a clearer message. The pages were also restyled. The automated tests pass (23 passed, 28 subtests passed). The next step is editing and deleting sightings. See [Sprint status](docs/sprint-status.md) for details.

Sprint 4 is complete. It filled gaps in the automated tests: 14 new tests check edge cases such as the 1900 and today date limits, failure paths, and bad responses from the place lookup. One of the new tests found a bug where the place lookup crashed if the service sent back a result with no coordinates, and that bug is now fixed. How the app works did not change. The automated tests pass (37 passed). See [Sprint status](docs/sprint-status.md) for details.

Sprint 5 is complete. It added the map page, which shows a chosen species' sightings as pins, and a check that rejects sightings on land. The automated tests pass (48 passed). See [Sprint status](docs/sprint-status.md) for details.

### Post-Course Work

The course is over, and I am continuing the project on my own. In December 2026, I added real shark zones to the map: recorded occurrences from OBIS and nursery habitat from NOAA, with a checkbox for each zone type and source credits. The automated tests pass (71 passed). The next step is editing and deleting sightings. See [Sprint status](docs/sprint-status.md) for details.

## Project Documents

- [Project vision](docs/project-vision.md)
- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Sprint status](docs/sprint-status.md)
- [AI usage](docs/ai-usage.md)
- [Manual verification](docs/manual-verification.md) (Sprint 2)

## Repository Foundation

This repository includes:

- `AGENTS.md` for AI and repository working rules.
- `.gitignore` for local secrets, virtual environments, caches, and generated databases.
- `.gitattributes` for consistent text handling across platforms.
- `requirements.txt` for Python dependencies.
- `src/` for the application code:
  - `src/app.py` and `src/db.py` for the Flask app and database helpers.
  - `src/schema.sql` and `src/seed.sql` for the database tables and starter data.
  - `src/sightings.py` and `src/templates/sightings/` for the sighting form and list.
  - `src/geocoder.py` for the OpenStreetMap place lookup.
  - `src/shark_map.py`, `src/templates/map/`, and `src/static/map.js` for the map page.
  - `src/zone_sources.py` for downloading map zones from OBIS and NOAA.
  - `src/templates/base.html` and `src/static/style.css` for the shared page layout and style.
- `tests/` for automated tests (pytest), with `pytest.ini` pointing pytest at `src/`.
