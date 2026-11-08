# Architecture

## Overview

Shark Data uses a simple structure with three main parts:

- Client (browser pages)
- Server (Flask application)
- Data and persistence (SQLite database)

This document describes what is **actually built** as of Sprint 2 (the sighting form and sightings list). Parts of the original plan that are not built yet are listed under [Planned, not yet built](#planned-not-yet-built).

## Architecture sketch

```text
User
  |
  v
Client (HTML pages rendered from Jinja templates)
  |   GET /sightings/, GET /sightings/new, POST /sightings/new
  v
Server (Flask app: src/app.py + src/sightings.py blueprint)
  |   SQL queries through db.py
  v
Data and persistence (SQLite: src/instance/shark_data.db)
```

## Client

The client is two plain HTML pages built from Jinja templates in `src/templates/`. There is no JavaScript yet.

- `templates/sightings/list.html` shows a table of all sightings (date, species, location, estimated length, observer, notes) and a link to add a sighting.
- `templates/sightings/form.html` is the new sighting form. Species is a dropdown filled from the database. The form uses basic browser checks (`required` fields, a date picker, and a number pattern for length), and shows any error messages the server sends back.

## Server

The server is a Flask application in the `src/` folder, split into three files:

- `app.py` uses an app factory (`create_app`) that sets the database path, registers the database helpers, and registers the sightings blueprint. Tests pass their own settings, such as a temporary database.
- `db.py` opens one SQLite connection per request, turns on foreign keys, closes the connection at the end of the request, and adds the `flask init-db` command.
- `sightings.py` holds the sightings routes and the validation rules.

The server validates every sighting before saving it, so bad data cannot reach the database even if the browser checks are skipped:

- Species is required and must exist in the `species` table.
- Date is required and must match `YYYY-MM-DD`.
- Location is required.
- Estimated length is optional, but if entered it must be a plain number (no `e`, like `1e5`).

## Routes

| Method | Route | What it does | Returns |
|---|---|---|---|
| GET | `/sightings/` | Loads all sightings joined with species names, newest date first | Sightings list page |
| GET | `/sightings/new` | Loads the species for the dropdown | Empty sighting form |
| POST | `/sightings/new` | Validates the form fields and saves the sighting if valid | Redirect to `/sightings/` on success, or the form again with error messages |

All routes return full HTML pages. There are no JSON endpoints yet.

## Data

The SQLite database file is `src/instance/shark_data.db`. It is not stored in git; `flask --app src/app init-db` creates it.

- `src/schema.sql` drops and recreates the tables.
- `src/seed.sql` loads starter species and sightings.

Tables:

- `species`: one row per shark species (common name, scientific name, family, habitat, max length, diet, conservation status). Read-only in Sprint 2.
- `sightings`: one row per sighting (species, date, location, latitude and longitude, estimated length, observer, notes, created time). Each sighting links to one species with a foreign key.

## Interface / API Boundary

The main boundary is between the **client (browser)** and the **Flask server**. The browser never talks to the database directly; every request goes through Flask.

| Action | Browser sends | Flask returns |
|---|---|---|
| View sightings | `GET /sightings/` | Sightings list page |
| Log a sighting | Form fields: species, date, location, estimated length, observer, notes | Sightings list on success, or the form again with error messages |

**Why this boundary is useful**

- All validation happens in one place on the server, so bad data can't reach the database from the browser.
- The pages can change without changing the database code, and the database can change without rewriting the pages.

## Planned, not yet built

These parts of the Sprint 1 design are still planned for later sprints:

- **Client:** species list and search, species detail page, species map (Leaflet), and an edit form for sightings.
- **Server:** searching and filtering species, showing species details and map zones, and editing and deleting sightings.
- **Data:** a map zones table (each zone linked to one species) and length ranges (min/max) for species.
- **Planned boundary additions:**

| Action | Browser sends | Flask returns |
|---|---|---|
| Search species | Text typed in the search bar | Matching species names (JSON) |
| View a species | Species ID in the URL | Species detail page |
| Load map zones | Species ID | That species' zones as shapes (JSON) |

Search suggestions and map zones are planned to return JSON, because JavaScript will need to update the page without reloading it.

## Open questions

- Where will the map zone data come from?
- Which sources will be used for species information, and how will accuracy be checked?
- How will zone shapes (polygons) be stored in SQLite?
