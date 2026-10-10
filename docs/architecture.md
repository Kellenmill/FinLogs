# Architecture

## Overview

Shark Data uses a simple structure with three main parts:

- Client (browser pages)
- Server (Flask application)
- Data and persistence (SQLite database)

The app is built with Python, Flask, and SQLite, with Leaflet for the map.

## Components

## Client

The client shows shark species, the species map, and sightings to the user. It is made of a few simple pages:

- Species list and search
- Species map
- Sightings list
- Sighting form (create and edit)

## Server or application logic

The Flask application handles user actions:

- Searching and filtering species
- Showing species details and map zones
- Creating, viewing, editing, and deleting sightings

It enforces rules such as requiring every sighting to have a species, a date, and a location.

## Data and persistence

The SQLite database stores:

- Species
- Sightings, each linked to one species
- Map zones, each linked to one species

The `flask init-db` command creates the tables from `schema.sql` and loads starter data from `seed.sql`.

## Architecture sketch

```text
User
  |
  v
Client (browser pages + Leaflet map)
  |
  v
Server (Flask app)
  |
  v
Data and persistence (SQLite)
```

## Interface / API Boundary

The main boundary is between the **client (browser)** and the **Flask server**. The browser never talks to the database directly; every request goes through Flask.

**What crosses the boundary**

| Action | Browser sends | Flask returns |
|---|---|---|
| Search species | Text typed in the search bar | Matching species names (JSON) |
| View a species | Species ID in the URL | Species detail page |
| Load map zones | Species ID | That species' zones as shapes (JSON) |
| Log a sighting | Form fields: species, date, location, estimated length, observer, notes | Sightings list on success, or the form again with error messages |

Most actions return full pages built by Flask. Search suggestions and map zones return JSON, because JavaScript needs to update the page without reloading it (suggestions while typing, and drawing zones on the Leaflet map).

**Why this boundary is useful**

- All validation happens in one place on the server, so bad data can't reach the database from the browser.
- The pages, search, or map code can change without changing the database code, and the database can change without rewriting the pages.

## Open questions

- Where will the map zone data come from?
- Which sources will be used for species information, and how will accuracy be checked?
- How will zone shapes (polygons) be stored in SQLite?
