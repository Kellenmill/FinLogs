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

## Open questions

- Where will the map zone data come from?
- Which sources will be used for species information, and how will accuracy be checked?
- How will zone shapes (polygons) be stored in SQLite?
