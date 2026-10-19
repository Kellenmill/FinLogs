# Shark Data

Shark Data is a CIT 381: AI Software Engineering I project. It is a web app for marine biologists and researchers to search shark species, view a map of where sharks live, and record their own shark sightings.

It is built with Python, Flask, and SQLite.

## Current Sprint Status

Sprint 1 is complete. It defined the project vision, requirements, architecture, and AI-use records, and added starter code for the Flask app and SQLite database.

Sprint 2 is in progress. It has produced a small piece of working code: a basic draft of the sighting form, which saves valid sightings to the database and shows them in a sightings list. It also adds automated tests for the form, run with `python -m pytest -v` (13 passing). See [Sprint status](docs/sprint-status.md) for details.

## Sprint 1 Documents

- [Project vision](docs/project-vision.md)
- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Sprint status](docs/sprint-status.md)
- [AI usage](docs/ai-usage.md)

## Repository Foundation

This branch includes:

- `AGENTS.md` for AI and repository working rules.
- `.gitignore` for local secrets, virtual environments, caches, and generated databases.
- `.gitattributes` for consistent text handling across platforms.
- `requirements.txt` for Python dependencies.
- `app.py` and `db.py` for the Flask app and database helpers.
- `schema.sql` and `seed.sql` for the database tables and starter data.
- `sightings.py` and `templates/sightings/` for the sighting form and list.
- `tests/` for automated tests (pytest).
