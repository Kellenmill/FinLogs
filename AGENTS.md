# AGENTS.md

## Project Context

This is **FinLogs**, a student project that began in **CIT 381**, where it was called Shark Data.

FinLogs is a Flask web app for marine biologists and researchers. It lets users search and filter shark species, view a map of where species live, and create, view, edit, and delete shark sightings.

Agents should prioritize understanding the existing code and project documents before making changes, and should avoid unnecessary complexity or broad rewrites. Keep the project small enough to build across course sprints.

## Project Documents

Read the relevant documents before starting a task:

* `README.md` — project overview and current sprint status
* `docs/project-vision.md` — goals, intended users, scope, and out-of-scope items
* `docs/requirements.md` — functional, data, and non-functional requirements
* `docs/architecture.md` — client, server, and data structure
* `docs/ai-usage.md` — record of how AI has been used

If a requested change conflicts with these documents, point out the conflict before making the change.

## Technology

* Python
* Flask
* SQLite (using Python's built-in `sqlite3` module, no ORM)
* Jinja templates for pages
* Leaflet for the map (planned)

Do not add new frameworks, ORMs, or front-end build tools unless explicitly requested.

## Repository Layout

* `src/app.py` — Flask app factory (`create_app`)
* `src/db.py` — SQLite connection helpers and the `init-db` command
* `src/sightings.py` — sighting routes and validation
* `src/schema.sql` — table definitions (`species`, `sightings`)
* `src/seed.sql` — starter species and sighting data
* `src/instance/shark_data.db` — local database (generated, not committed)
* `src/templates/` — Jinja page templates; `src/static/` for CSS and JavaScript (not created yet)
* `tests/` — pytest tests; `pytest.ini` adds `src/` to the import path
* `docs/` — project documents

Follow the standard Flask layout when adding pages and static files.

## Scope

In scope for the first version:

* A database of 30–50 shark species
* Searching, filtering, and browsing species
* A simple map of shark zones for one species at a time
* Full create, view, edit, and delete support for sightings

Out of scope (do not add these):

* User accounts or authentication
* Live shark tracking
* Photo uploads
* Animals other than sharks
* Verifying whether a sighting is legitimate
* Cloud deployment, analytics, AI features, or mobile apps

## Development Workflow

Use a **single-agent development workflow**.

The agent responsible for a task should:

1. Inspect the relevant repository files, documents, and existing implementation.
2. Understand the requested change and its relationship to existing behavior.
3. Make the smallest reasonable set of changes.
4. Verify the changes using the checks listed under Verification.
5. Summarize what was changed and what was verified.

Do not introduce a multi-agent workflow unless explicitly requested.

## Repository Boundaries

* Respect `.gitignore`.
* Work only within the repository and files relevant to the requested task.
* Do not access, modify, or create files outside the repository unless explicitly requested.
* Do not modify unrelated parts of the project.
* Preserve existing project structure and conventions.

## Database

* `flask --app src/app init-db` **drops and recreates all tables**, which deletes every sighting. Ask before running it.
* Changes to tables go in `schema.sql`, and matching starter data goes in `seed.sql`.
* Keep foreign keys enabled (`PRAGMA foreign_keys = ON` in `db.py`).
* Use parameterized queries (`?` placeholders). Never build SQL by joining strings with user input.
* Do not commit the `.db` file.

## Security and Secrets

**Never expose, print, commit, or request secrets or private credentials.**

This includes, but is not limited to:

* API keys
* Passwords
* Access tokens
* Private keys
* `.env` files
* Other sensitive configuration

If a task requires credentials, use the project's existing configuration (such as `.env`) rather than requesting or exposing the credential itself.

Do not include secrets in source code, logs, test output, error messages, documentation, or Git commits.

## Changes

Prefer **bounded, focused changes** over broad or unrelated rewrites.

When making a change:

* Modify only what is necessary to accomplish the requested task.
* Preserve existing behavior unless the requested change intentionally modifies it.
* Follow existing naming, formatting, architecture, and implementation patterns.
* Reuse existing helpers in `db.py` and existing dependencies when appropriate.
* Do not introduce unnecessary dependencies or abstractions.
* Do not refactor unrelated code while completing a task.
* If a new dependency is truly needed, add it to `requirements.txt` and explain why.

When a bug can be fixed with a small targeted change, prefer that over rewriting the surrounding implementation.

## Uncertainty

**Identify uncertainty rather than inventing project facts.**

If information is unavailable or ambiguous:

* Say what is known.
* Clearly identify what is uncertain.
* Inspect the repository for additional evidence when possible.
* Ask for clarification when the uncertainty materially affects the implementation.

Do not invent shark data. Species facts (size, diet, habitat, conservation status) and map zones must come from a real source, and the source should be noted. If no source is available, leave the value blank and say so.

Do not claim that a command, test, feature, dependency, or configuration exists unless it has been verified.

## Verification

There are no automated tests yet. After making changes, verify what is possible, such as:

* The app starts: `flask --app src/app run`
* The database builds without errors from `schema.sql` and `seed.sql` (only with permission, since it resets data)
* Changed pages load and behave as expected in the browser
* Tests, once they exist

Only report verification as successful if it was actually performed.

If verification cannot be performed, explain what could not be checked and why.

## Git

Keep Git changes focused and reviewable.

**Do not create commits or push.** When a change is ready, summarize it and suggest a commit message; the student will review and commit it.

Suggested commit messages should be short, use a type prefix, and describe what changed, for example:

* `docs: add architecture notes`
* `feat: add species search route`
* `fix: correct sighting date validation`
* `test: add species route test`
* `refactor: simplify sighting queries`
* `chore: update .gitignore`

Avoid vague messages such as `changes`, `updates`, or `fixed stuff`.

Before finishing a task, inspect the resulting changes when possible.

Do not:

* Force-push
* Rewrite Git history
* Delete branches
* Commit secrets or the database file
* Revert unrelated user changes
* Modify unrelated files

Respect existing uncommitted work. Do not overwrite or discard changes that were already present unless explicitly instructed.

## Completion Summary

When a task is complete, provide a concise summary containing:

1. **Changes made**
2. **Verification performed**
3. **Remaining uncertainty or follow-up work**, if any
