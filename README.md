# Shark Data

Shark Data is a CIT 381: AI Software Engineering I project. It is a web app for marine biologists and researchers to search shark species, view a map of where sharks live, and record their own shark sightings.

It is built with Python, Flask, and SQLite.

## Prototype Purpose

The Sprint 2 prototype shows one small feature slice of the project that connects a client, a server, and a database: **logging and listing shark sightings**. A user fills out a sighting form in the browser, Flask checks the input, and valid sightings are saved to SQLite and shown on a sightings list. The slice also includes automated tests that check the basic normal and error cases for the form.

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

2. Install the dependencies listed in `requirements.txt` (Flask and pytest):

   ```bash
   pip install -r requirements.txt
   ```

3. Create the database and load the starter species and sightings. The database file is not stored in the repository, so this step is required on a fresh clone. Running it again resets the data.

   ```bash
   flask --app src/app init-db
   ```

4. Start the app:

   ```bash
   flask --app src/app run
   ```

5. Open <http://localhost:5000/sightings/> in a browser. (There is no home page yet, so `http://localhost:5000/` shows "Not Found".)

To run the automated tests:

```bash
python -m pytest -v
```

## Expected Behavior

- `/sightings/` shows a table of all recorded sightings, newest date first, including the starter sightings from `seed.sql`.
- The **Add a sighting** link opens a form with species, date, location, estimated length, observer, and notes. Species, date, and location are required.
- Submitting a valid sighting saves it and returns to the sightings list, where the new sighting appears.
- Submitting an invalid sighting (missing location, a date not in `YYYY-MM-DD` format, an impossible date such as `2026-02-30` or a future date, or a length that is not a plain number such as `1e5`) does not save anything. The browser or the form shows an error message explaining what to fix.
- Sightings stay saved after the app is stopped and started again.

## Intentionally Deferred Features

These are part of the project plan but are not in the Sprint 2 prototype:

- Editing and deleting sightings
- Species search and species detail pages
- The species map and map zones (Leaflet)
- Storing species lengths as ranges (min/max) instead of a single maximum length

## Current Sprint Status

Sprint 1 is complete. It defined the project vision, requirements, architecture, and AI-use records, and added starter code for the Flask app and SQLite database.

Sprint 2 is complete. It added the sighting form and sightings list, server-side validation, and automated tests (13 passing), along with manual verification and an AI implementation review (in [AI usage](docs/ai-usage.md)).

Sprint 3 is in progress. The sighting form now rejects impossible dates (dates that don't exist, dates before 1900, and future dates), with a new automated test for it. There is still more to go to finish the sighting form. See [Sprint status](docs/sprint-status.md) for the test command, results, and next step.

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
- `tests/` for automated tests (pytest), with `pytest.ini` pointing pytest at `src/`.
