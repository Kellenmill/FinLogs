-- Shark Data schema
-- Running this file resets the database (drops and recreates tables).

DROP TABLE IF EXISTS sightings;
DROP TABLE IF EXISTS species;

-- Reference data: one row per shark species (read-mostly)
CREATE TABLE species (
    id                  INTEGER PRIMARY KEY,
    common_name         TEXT NOT NULL,
    scientific_name     TEXT UNIQUE,
    family              TEXT,
    habitat             TEXT,
    max_length_m        REAL,
    diet                TEXT,
    conservation_status TEXT  -- IUCN Red List category
);

-- User data: individual shark sightings (full CRUD)
CREATE TABLE sightings (
    id            INTEGER PRIMARY KEY,
    species_id    INTEGER NOT NULL,
    sighting_date TEXT NOT NULL,  -- ISO date, e.g. 2026-07-14
    location      TEXT NOT NULL,
    latitude      REAL,  -- from typed coordinates or the place lookup
    longitude     REAL,
    est_length_m  REAL,
    observer      TEXT,
    notes         TEXT,
    created_at    TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (species_id) REFERENCES species (id)
);
