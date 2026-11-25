# Requirements

## Functional requirements

### Species search and browse
- The user can view a list of all shark species in the app.
- The user can search for a species by common name or scientific name.
- The search bar suggests matching species as the user types.
- If no species match, the app shows a "No results" message.
- The user can filter and sort the species list.

### Species details
- The user can select a species to view its details.
- The detail page shows the species' key information: common name, scientific name, family, habitat, size, weight, preferred depth, diet, and conservation status.
- Numeric stats are shown as ranges where possible (for example, "4–6 m").
- The detail page shows a photo or illustration of the species, if one is available.

### Map
- The map is on its own page (`/map/`). The user picks a species from a dropdown on that page. *(Decided before building the map: one map page with a species picker, not a map on each species detail page.)*
- The map shows the selected species' recorded sightings as points.
- The user can view a map of where the selected species lives.
- The map can show these zone types: general range, migration routes, feeding areas, nursery zones, and breeding zones.
- The user can turn each zone type on or off.
- The map shows one species at a time.
- If a species has no data for a zone type, the app tells the user no data is available.

### Sightings
- The user can view a list of all recorded sightings.
- The user can create a sighting with a form: species, date, location, estimated length, observer, and notes.
- The user can edit a sighting.
- The user can delete a sighting.
- Each sighting is linked to one species.

### Data sources
- The app credits the external sources its species and map data come from.

## Data requirements

The app should track:

**Species**
- Common name (required)
- Scientific name
- Family
- Habitat
- Size (length) range
- Weight range
- Preferred depth range
- Diet (free text)
- Conservation status (IUCN Red List category)

**Zones**
- Species the zone belongs to
- Zone type (range, migration route, feeding, nursery, breeding)
- Zone shape (polygon)
- Time of year

**Sightings**
- Species (required)
- Sighting date (required)
- Location (required)
- Estimated length
- Observer
- Notes
- Date the record was created

## Assumptions

- The app covers sharks only.
- The first version includes 30–50 well-documented shark species.
- A species can have many zones and many sightings.
- A sighting belongs to one species.
- A species can exist in the app before it has any zones or sightings.
- Imported species and zone data is assumed to be clean and accurate.
- The app is used by a single researcher or a small trusted team, so anyone using it can edit or delete any sighting.

## Non-functional requirements

- Search suggestions, species pages, and the map should load within 1–2 seconds.
- The app should work in current desktop browsers (Chrome, Firefox, Edge).
- The app should use plain labels and simple screens.
- The app is built with Python, Flask, and SQLite, with Leaflet (or a similar library) for the map.
- The app should be small enough to build across course sprints.
- The code should be readable and organized.

## Testing and Verification Intent

These behaviors are checked by hand in the browser and by looking at the database. Logging a sighting is also covered by automated tests in `tests/test_sightings.py`.

### 1. Searching the species list

- **What should happen:** Typing in the search bar suggests species whose common or scientific name matches.
- **Normal case:** Typing "great" suggests Great White Shark and Great Hammerhead.
- **Edge case:** Typing "zzz" matches nothing.
- **Expected result:** Matching species appear as suggestions; with no matches, the app shows "No results."
- **Evidence:** The suggestions shown in the browser match the species in the database for several test searches, including a common name, a scientific name, and a search with no matches.

### 2. Viewing a species' zones on the map

- **What should happen:** Selecting a species from the list opens its page and shows its zones on the map.
- **Normal case:** Selecting Great White Shark shows its zones, and each zone type can be turned on and off.
- **Edge cases:** Species are selected from existing entries, so the user cannot pick a species that doesn't exist. If a species has no zone data, or someone visits a species URL that doesn't exist (for example, `/species/999`), the app handles it.
- **Expected result:** Zones appear on the map for the selected species. A species with no zones shows a "No data available" message, and a missing species shows a "not found" page instead of crashing.
- **Evidence:** The zones drawn on the map match the zone rows in the database for that species, and the no-data and not-found cases show the correct messages.

### 3. Logging a sighting

- **What should happen:** Submitting the sighting form saves a new sighting linked to a species.
- **Normal case:** A form with a species, date, and location (plus optional length, observer, and notes) is submitted.
- **Error case:** The date or location is left blank, or the date is not a real sighting date. *(Revised in Sprint 3.)* Before, a date could be fake as long as it followed the `YYYY-MM-DD` format. Now it must also be a real calendar date from 1900 to today. Examples of dates that are now rejected: `0026-08-01` (before 1900), `2026-45-90` (no month 45), `2026-02-30` (no February 30), and any future date.
- **Expected result:** A complete form saves the sighting to the database and sends the user back to the sightings list, where it appears. An incomplete form, or one with an impossible date, shows a message telling the user how to fix it and saves nothing. For an impossible date, the message is "Date must be a real calendar date from 1900 to today."
- **Error case (Sprint 3):** The location is not a real place or valid coordinates, or the estimated length is 0 or less. See [Sprint 3 Improvement](#sprint-3-improvement-real-sighting-locations) below.
- **Evidence:** The new sighting appears in the sightings list and as a new row in the `sightings` table; after a failed submission, the row count in the table is unchanged.

## Sprint 3 Improvement: Real Sighting Locations

### Updated requirement

A sighting's location must be a real place. The user can enter it in one of two ways:

- **A place name**, such as `Monterey Bay, California`. The app looks the name up with OpenStreetMap's Nominatim service and accepts it only if a match is found.
- **Coordinates** written as `latitude, longitude`, such as `36.8, -121.9`. The latitude must be from -90 to 90 and the longitude from -180 to 180.

For either kind of location, the app saves the latitude and longitude with the sighting.

Before Sprint 3, the location only had to be filled in, so text like `12345` or `!!!` was saved. Sprint 2 manual verification found this problem, and the mid-sprint checkpoint named it as the next step.

### Acceptance criterion

A sighting is saved only if its location is a place name that OpenStreetMap finds, or coordinates in range. Otherwise the form is shown again with a message saying what to fix, and nothing is saved.

### Observable behavior

| User enters | What the user sees | Saved? |
|---|---|---|
| `Monterey Bay, California` | Sent back to the sightings list, with the new sighting shown | Yes, with the place's latitude and longitude |
| `36.8, -121.9` | Sent back to the sightings list, with the new sighting shown | Yes, with those coordinates (no lookup needed) |
| `12345`, `!!!`, `x`, or `36.8` | "Location must be a place name (like Monterey Bay, California) or coordinates (like 36.8, -121.9)." | No |
| A made-up place, such as `Not a Real Place` | "Location not found. Check the spelling, or enter coordinates like 36.8, -121.9." | No |
| `91, 0` or `45, 181` | "Coordinates must have a latitude from -90 to 90 and a longitude from -180 to 180." | No |
| A place name while OpenStreetMap can't be reached | "Couldn't check the location right now. Try again, or enter coordinates like 36.8, -121.9." | No |

### Related change from peer feedback: estimated length

The peer review asked me to decide whether 0 is a valid length, and pointed out that the error for `-3` ("must be a number") was unclear. The criterion is now: **if an estimated length is entered, it must be a number greater than 0.** A shark cannot be 0 meters long, so 0 is not allowed. `0`, `0.0`, and negative numbers are rejected with "Estimated length must be a number greater than 0." and nothing is saved. Leaving the field blank is still allowed.

### Implemented vs. deferred

**Implemented in Sprint 3**

- The location check for place names and coordinates described above, with automated tests.
- Saving the latitude and longitude of each sighting (new `latitude` and `longitude` columns).
- Estimated length must be greater than 0, with a clearer error message and a test.
- Impossible dates are rejected (from the mid-sprint checkpoint).

**Deferred**

- Showing sightings on a map. The coordinates are saved, but there is no map yet. *(Done after Sprint 4: see the `/map/` page.)*
- Stricter place checking. OpenStreetMap accepts anything it recognizes, so some names that don't seem like real sighting places (such as a street or a business) are still accepted.
- Checking that a location is in or near the ocean. *(Done after Sprint 4: a sighting whose point is on land is now rejected with "That location is on land. Enter where the shark was seen in the water, such as coordinates like 36.8, -121.9." The check uses Natural Earth's land map, stored in `src/data/land-10m.json`. Because a town or island name finds a point on land, names like `Isla Guadalupe` are now rejected and the user enters coordinates instead.)*
- Editing and deleting sightings (planned next).

## Out of scope

- User accounts and authentication
- Live shark tracking data
- Photo uploads
- Animals other than sharks
- Verifying whether a sighting is legitimate
- Admin tools for editing species data
- Cloud deployment
- Analytics
- AI features
- Mobile app support