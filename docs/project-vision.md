# Project Vision

## Project

Shark Data is a web app that collects information about shark species and displays it through a searchable interface and a map of where sharks live. Users can also record and manage their own shark sightings.

## Problem

Information about sharks is spread across many different sources, which makes it slow to find and compare. It is also hard to get a quick visual sense of where different shark species tend to live.

## Intended users

The first users are marine biologists and researchers who need quick access to shark data and a simple way to log sightings.

Secondary users:

- Students who need quick information about sharks for research or coursework
- People who are curious about sharks

## Goals

- Let a user browse, search, and filter shark species data
- Let a user view a map showing where shark species tend to live
- Let a user view all recorded sightings
- Let a user create a sighting by filling out a form (species, date, location, estimated length, observer, notes)
- Let a user edit and delete sightings
- Keep the app small enough to build in a course setting

## Why it matters

Many shark species are endangered. Marine biologists and environmentalists working on shark conservation benefit from having species information and sighting records easy to find in one place.

This is a good course project because it has a manageable scope, it involves real data and a database, and it is something I am interested in and will enjoy building.

## Initial scope

The first version should focus on:

- A database of 30–50 well-documented shark species with key information about each (such as habitat, size, diet, and conservation status)
- Searching and filtering that species data
- A simple map that displays shark zones
- A working sighting form with full create, view, edit, and delete support

## Engineering Core

The features that must work by the end of the term:

- A SQLite database of 30–50 shark species that users can browse, search, and filter
- Shark sightings that users can create, view, edit, and delete, with each sighting linked to a species
- A simple map that displays shark zones

## Exploration Zone

Optional features to try if time allows:

- Highlighting endangered species in the species list and on the map
- A comparison view to see two or three species side by side

## Technology

- Python
- Flask
- SQLite
- Leaflet (or a similar JavaScript map library) for the map (planned)

## Out of scope

- User accounts
- Live shark tracking
- Photo uploads
- Animals other than sharks
- Verifying whether a sighting is legitimate

## Decisions and known limitations

- **No user ownership of sightings.** The first version assumes a single researcher or a small trusted team. Anyone using the app can edit or delete any sighting. Supporting separate users would require accounts, which are out of scope.
- **Limited species count.** There are over 500 known shark species. Starting with 30–50 keeps data entry and fact-checking manageable. More species can be added later.

## Open questions

- **Map data source.** Where will the shark zone and range data come from? This still needs to be decided. Google Earth will not be used.
- **Species data source.** Which sources will be used for species information, and how will accuracy be checked?