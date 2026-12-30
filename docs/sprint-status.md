# Sprint Status

## Current Status

The course is over, and Sprints 1–5 are complete. I am continuing the project on my own. The map page now shows real shark zones as well as sightings. Editing and deleting sightings are still not built.

## Post-Course Work: Shark Zones on the Map (December 2026)

This was done after the class ended and is not part of a sprint. It builds on the map page from Sprint 5.

### Goal

Add real shark data to the map page.

### Implementation completed

- **Zones table:** `src/schema.sql` has a new `zones` table. Each row has a species, zone type, shape (GeoJSON text), source, and download date.
- **Zone download:** the new `flask --app src/app refresh-zones` command (`src/zone_sources.py`) downloads zones from OBIS and NOAA. It creates the table if it is missing, replaces only zone data, and keeps the old zones if a download fails. It never changes sightings, so the database did not have to be rebuilt with `init-db`.
- **Zones on the map:** each zone type has a checkbox to turn it on or off. Types without data say "No data available". The sources and download date are shown under the map.
- **Scroll position:** choosing a different species no longer jumps back to the top of the page.

### Zones downloaded

Counts from running `refresh-zones` on 2026-12-29 (4,961 zones in total):

| Species | Recorded occurrences (OBIS) | Nursery (NOAA) |
|---|---|---|
| Great White Shark | 579 | 1 |
| Tiger Shark | 754 | 1 |
| Bull Shark | 271 | 1 |
| Whale Shark | 1,111 | No data |
| Great Hammerhead | 278 | No data |
| Shortfin Mako | 1,218 | No data |
| Basking Shark | 747 | No data |

An OBIS zone is a 1-degree square with at least one record. A nursery zone is one shape that can have many separate pieces.

### Requirements addressed

- [Map](requirements.md#map): zone types that can be turned on and off, and a message when a zone type has no data.
- [Data sources](requirements.md#data-sources): the map credits where its zone data comes from.
- [Viewing a species' zones on the map](requirements.md#2-viewing-a-species-zones-on-the-map).

### Verification

**Automated tests** (run from the main project folder):

```bash
python -m pytest
```

**Observed result:** 71 passed, 74 subtests passed. There were 48 tests before the zones work. It added 16 tests in the new `tests/test_zone_sources.py` and 7 in `tests/test_map.py`. The zone tests use fake downloads, so they work offline.

**Real download:** All 10 downloads succeeded. The `sightings` and `species` tables were compared before and after, and they were identical.

**Browser checks run by Claude Code:** Using Microsoft Edge and a copy of the database, it checked that zones are drawn for all 7 species, that each checkbox only changes its own zone type, that pins and popups still work, that a message appears if the zones can't load, and that the scroll position is kept.

**My own browser checks:** I checked that the zones loaded on the map, that I couldn't check the boxes for zone types with no data, and that the page stayed in the same position after I selected a new shark. All of these worked.

**What remains unverified:** The automated tests do not run JavaScript, so drawing the zones, the checkboxes, and the scroll position are only covered by the browser checks. The page was only checked in Edge, not Chrome or Firefox.

### Remaining limitations

- Sightings cannot be edited or deleted yet.
- There is no data source yet for migration routes, feeding areas, or breeding zones.
- OBIS zones show where a species has been recorded, not its official range. Empty areas may just mean nobody recorded sharks there.
- Records that OBIS flags as on land are left out. For bull sharks that was about 40% of records, and some may be real sharks in rivers or estuaries.
- Nursery zones only cover US Atlantic and Gulf waters, so places like California are not included.
- Zones do not store a time of year, because neither source's download includes one.

### Next step

Add editing and deleting sightings.

## Sprint 5 Record

### Goal

Add a map page that shows where each species has been sighted, and stop sightings on land from being saved.

### Implementation completed

- **Map page:** `/map/` has a species dropdown and shows the chosen species' sightings as pins (`src/shark_map.py`, `src/static/map.js`). Sightings without coordinates are counted in a message instead of drawn.
- **Land check:** a sighting whose location is on land is rejected with a message asking for a spot in the water (`src/ocean.py`). It uses Natural Earth's land map, stored in `src/data/land-10m.json`, so it works offline.
- **Tests:** 11 new tests: 8 for the map page (`tests/test_map.py`), 2 for the land check (`tests/test_ocean.py`), and 1 for rejecting land locations on the form (`tests/test_sightings.py`).

### Verification

The automated tests pass (48 passed, 57 subtests passed). This result is from running them on 2026-12-29, before the post-course work was added.

I did not record any manual checks for this sprint.

### Limitations at the end of the sprint

- The map showed sightings only, with no shark zones.
- Sightings could not be edited or deleted.
- Coastlines in the land map are simplified, so a point right at the shore may be counted as either land or water.

## Sprint 4 Record

### Engineering concern investigated

Gaps in my test cases and more checking of failure paths.

### Baseline evidence

Before any changes, there were 23 tests in `tests/test_sightings.py`. Some edge cases were already tested, such as `test_date_without_four_digit_year_saves_nothing` and `test_out_of_range_coordinates_show_error_and_save_nothing`. I was still missing some edge case tests, error handling tests, and boundary tests. For example, there was no test that today and 1900-01-01 are accepted, and no test that 1899-12-31 is rejected. The real place lookup in `src/geocoder.py` was never run by any test, because every test used a fake lookup.

### Requirements verified

The requirements did not change, so `docs/requirements.md` was not edited. The new tests and the fix verify these existing requirements:

- [Testing and Verification Intent, 3. Logging a sighting](requirements.md#3-logging-a-sighting) (dates from 1900 to today).
- [Sprint 3 Improvement: Real Sighting Locations, Updated requirement](requirements.md#updated-requirement) (latitude from -90 to 90 and longitude from -180 to 180).

### AI-supported investigation

AI suggested tests for the gaps, and when it ran them, one of the tests found a bug in my code. The bug was in `lookup_place()` in `src/geocoder.py`. When the lookup service sent back a result with no coordinates, it crashed, and the user would see an error page instead of the "Couldn't check the location right now" message.

### Action taken

I decided to add the tests because they were beneficial to the testing, and they revealed a bug. I added 14 tests:

- 8 tests in `tests/test_sightings.py`: `test_today_and_1900_are_accepted`, `test_date_before_1900_shows_error_and_saves_nothing`, `test_list_shows_blank_optional_fields_as_empty`, `test_list_escapes_html_in_notes`, `test_form_keeps_every_value_after_error`, `test_negative_corner_coordinates_are_saved`, `test_all_required_fields_missing_shows_every_error`, and `test_sql_text_in_notes_is_saved_as_plain_text`.
- 6 tests in the new `tests/test_geocoder.py`, which test the real `lookup_place()` with the network faked using `unittest.mock`: a found place, no results, the request sent, network problems, bad JSON, and a result with no coordinates.

I also accepted the bug fix: `lookup_place()` now turns a result with no coordinates into a `GeocoderUnavailable` error, which the form already handles.

### Verification

**Command and method:** I ran the automated tests from the main project folder, and checked some of the cases by hand in the browser.

```bash
python -m pytest
```

**Expected result:** All 37 tests pass, and the cases checked by hand behave the way the requirements say.

**Observed result:** Before the fix, 36 of 37 tests passed. The one that failed was `test_result_without_coordinates_raises_unavailable`, because the tests had revealed the bug. After the fix, all 37 passed. The cases I checked by hand in the browser also worked as expected.

**What the evidence supports:** The results show that dates and coordinates at the edges of their allowed ranges, and bad replies from the place lookup, are handled the way the requirements say.

**What remains unverified:** The place lookup was only tested with a fake lookup service, never the real OpenStreetMap service. Some of the new tests I wasn't sure how to check by hand, so those are only checked by the automated tests.

### Broader verification

I ran the full test suite, not just the new tests. I also checked some of the cases by hand in the browser, for the tests I knew how to check myself. Those worked as expected. I wasn't sure how to check the rest by hand.

### Remaining limitations

- Sightings cannot be edited or deleted yet.
- The place lookup is only tested with a fake lookup service, never the real OpenStreetMap service.

### Current status

Sprint 4 is finished.

## Sprint 3 Final Record

### Goal

Finish the sighting form's validation so that only realistic sightings are saved. The main improvement is checking that a sighting's location is a real place. See [Requirements, Sprint 3 Improvement](requirements.md#sprint-3-improvement-real-sighting-locations).

### Implementation completed

- **Real dates** (from the checkpoint): `is_real_sighting_date()` rejects dates that don't exist, dates before 1900, and future dates.
- **Real locations:** `location_error()` in `src/sightings.py` rejects text that isn't a place name or coordinates, such as `12345` or `!!!`. Coordinates must be in range (latitude -90 to 90, longitude -180 to 180). Place names are looked up with OpenStreetMap Nominatim through the new `src/geocoder.py`, and a place that isn't found is rejected. If the lookup can't be reached, the form says so and suggests entering coordinates.
- **Coordinates saved:** `src/schema.sql` has new `latitude` and `longitude` columns, the route saves them for every new sighting, and the starter sightings in `src/seed.sql` include them.
- **Length greater than 0** (peer feedback): `0`, `0.0`, and negative lengths are rejected with "Estimated length must be a number greater than 0."
- **Restyle:** a shared `base.html` layout and `style.css` stylesheet for both pages. This changed the look, not the behavior.
- **Tests:** new tests in `tests/test_sightings.py` for zero and negative lengths, good place names and coordinates, junk locations, made-up places, a lookup outage, coordinates skipping the lookup, saved latitude and longitude, and out-of-range coordinates. The tests use a fake lookup, so they don't need internet.

### Verification

#### 1. Automated tests

**Behavior checked:** The sighting form only saves a sighting when the length is greater than 0 (or blank), the location is a found place name or in-range coordinates, and the date is real. Invalid input shows the right error and saves nothing, and valid input saves the right latitude and longitude.

**Command** (run from the main project folder):

```bash
python -m pytest -v
```

**Expected result:** All tests pass, including the new Sprint 3 tests:

- `test_zero_or_negative_length_shows_error_and_saves_nothing`
- `test_named_and_coordinate_locations_are_saved`
- `test_junk_location_shows_error_and_saves_nothing`
- `test_made_up_place_shows_error_and_saves_nothing`
- `test_lookup_outage_shows_error_and_saves_nothing`
- `test_coordinates_skip_the_place_lookup`
- `test_place_name_saves_looked_up_coordinates`
- `test_typed_coordinates_are_saved`
- `test_out_of_range_coordinates_show_error_and_save_nothing`

**Observed result:**

```text
23 passed, 28 subtests passed in 1.77s
```

**Limitation:** The tests replace OpenStreetMap with a fake lookup that only knows three places, so they never talk to the real service. They prove the form handles "found", "not found", and "service down" correctly, but not that the real Nominatim service gives good answers.

#### 2. Integration evidence

**Behavior checked:** The connected parts work together: the Flask route, the validation in `sightings.py`, the place lookup boundary, the SQLite database, and the sightings list page.

**How:** The automated tests are also integration checks. Each test sends a real form submission through Flask's test client to `POST /sightings/new`, which runs the full route against a fresh SQLite database built from `schema.sql` and `seed.sql`. The tests then read the database to check the row count and the saved `latitude` and `longitude`. In the browser, the same path ran with the real OpenStreetMap service and the real database.

**Expected result:** A valid sighting goes from the form, through validation and the lookup, into the `sightings` table with coordinates, and then shows on `/sightings/`. An invalid sighting stops at validation and the table doesn't change.

**Observed result:** The tests confirmed the saved coordinates and unchanged row counts. In the browser, the valid coordinates sighting was saved and shown on the list, and rejected sightings didn't appear.

**Limitation:** The browser check only reached the real OpenStreetMap service with a fake place name (the "not found" path). A real place name being found and saved with its looked-up coordinates was only checked by the automated tests with the fake lookup.

#### 3. Manual verification

**Setup:** Rebuilt the database with `flask --app src/app init-db` (needed for the new `latitude` and `longitude` columns), started the app with `flask --app src/app run`, and opened <http://localhost:5000/sightings/new>.

| Behavior checked | Action | Expected result | Observed result | Pass? |
|---|---|---|---|---|
| Length must be greater than 0 | Entered a length of `0` | Not saved; "Estimated length must be a number greater than 0." | Rejected with the error | Yes |
| Place name must be real | Entered a fake place name | Not saved; "Location not found..." | Rejected with the error | Yes |
| Coordinates must be in range | Entered coordinates out of range | Not saved; "Coordinates must have a latitude from -90 to 90 and a longitude from -180 to 180." | Rejected with the error | Yes |
| Valid coordinates are saved | Entered valid coordinates | Saved and shown on the sightings list | Accepted and saved | Yes |

**Limitations:**

- I did not manually test a negative length, a real place name, or what happens when there is no internet. Those are only covered by the automated tests.
- The real place lookup accepts some names that don't seem like real places, so "found by OpenStreetMap" doesn't always mean "a real place where a shark could be seen."

### What the evidence establishes

Invalid lengths, junk locations, made-up places, and out-of-range coordinates are rejected and nothing is saved, and valid coordinates and found place names are saved with their latitude and longitude. The improvement works with the rest of the app: a sighting goes from the form through validation into the database and onto the list. What is less proven is how well the real OpenStreetMap lookup decides what counts as a real place.

### Peer-feedback status

**Feedback received:** "Decide whether 0 is a valid length. Then either reject values ≤ 0 with a clear message, or check `is not None` instead of using `or` so that 0 is stored as entered. Add one test for whichever behavior you choose. Separately, a length of -3 is correctly rejected, but the message says 'must be a number.' A clearer message would help."

**Status:** Fully addressed.

**Owner response:** I decided that 0 is not a valid length. A shark cannot be 0 meters long, so it shouldn't be allowed. The form now rejects any length of 0 or less, and the message for both 0 and negative numbers is "Estimated length must be a number greater than 0." I added `test_zero_or_negative_length_shows_error_and_saves_nothing`, which tries `0`, `0.0`, `.0`, `000`, `-2`, and `-0.5`, and checks that each one shows the message and saves nothing. The browser check on the form was also updated so it doesn't allow 0.

### Limitations and incomplete work

- Sightings cannot be edited or deleted yet.
- The place lookup accepts anything OpenStreetMap recognizes, so some names that don't seem like real places are still accepted. I plan to refine this.
- Logging a sighting with a place name needs internet. Coordinates work offline.
- A database made before Sprint 3 must be rebuilt with `init-db`, which deletes existing sightings.
- Species search, species pages, and the map are not built yet. The saved coordinates are not shown anywhere yet.

### Next step

Add editing and deleting sightings, so the app supports full create, view, edit, and delete for sightings. Editing should reuse the same validation as the new sighting form.

### Code path explanation

The code path for saving a sighting's location is explained in [Architecture, Code Path](architecture.md#code-path-saving-a-sighting-location).

## Sprint 3 Mid-Sprint Checkpoint

### Requirement change

The sighting date acceptance criterion in `docs/requirements.md` (section 3, Logging a sighting) was revised. Before, a date could be fake as long as it followed the `YYYY-MM-DD` format, such as `0026-08-01` or `2026-45-90`. Sprint 2 manual verification found this problem. Now the date must also be a real calendar date from 1900 to today.

### Current progress

- `src/sightings.py` has a new `is_real_sighting_date()` check. It rejects dates that don't exist (like `2026-45-90` or `2026-02-30`), dates before 1900, and future dates. The form shows "Date must be a real calendar date from 1900 to today." and saves nothing.
- `tests/test_sightings.py` has a new test, `test_impossible_date_shows_error_and_saves_nothing`.

### Test command

Run from the main project folder:

```bash
python -m pytest -v
```

### What the test checks

The test submits the form with `0026-08-01`, `2026-45-90`, `2026-02-30`, and tomorrow's date. For each one, it checks that the form comes back (status 200, not a redirect), that the new error message is shown, and that the number of sightings doesn't change.

### Observed result

```text
14 passed, 6 subtests passed in 1.15s
```

I also tested it by hand in the browser. At first, invalid dates were still saved because an old Flask server was still running. After I stopped it and restarted the app, invalid dates were rejected with the new error message.

### What the evidence establishes

The newly added date check works as intended: impossible, pre-1900, and future dates are rejected and nothing is saved. It does not prove that the sighting form is fully finished.

### Incomplete work

- Adding the rest of the code and tests needed to finish the sighting form, such as editing and deleting sightings.
- A location made up of only numbers is still accepted.
- Species search, species pages, and the map are not built yet.

### Next step

Make sure a location entered is a real location (starting with rejecting locations that are only numbers).

## Sprint 2 Record

## Established This Sprint

- A sighting form for logging a new shark sighting
- A sightings list page that shows all recorded sightings
- Server-side validation for the sighting form
- Automated tests for logging a sighting (`tests/test_sightings.py`)

## Current Limitations

- Sightings cannot be edited or deleted yet.
- Users must pick a species from a dropdown; there is no species search yet.
- The species list, species detail page, and map have not been built.
- The schema still stores a single maximum length, and there is no zones table yet.

## Next Steps

- Add editing and deleting sightings.
- Replace the species dropdown on the sighting form with a species search.
- Add more tests for the new features.
- Decide whether the schema update (length ranges and zones table) happens in Sprint 2 or moves to Sprint 3.

## Test Evidence

### Requirement

**Logging a sighting.** A sighting must be saved to the database only when it is valid, and an invalid sighting must never be saved. A valid sighting has:

- a species that exists in the database;
- a date in a sensible format (`YYYY-MM-DD`, with a four-digit year);
- a location;
- an estimated length that is a plain number, if one is entered (the field is optional).

### Test file and tests

File: `tests/test_sightings.py`

Key tests include:

- `test_optional_fields_can_be_blank` (normal case)
- `test_missing_date_shows_error_and_saves_nothing` (error case)
- `test_missing_location_shows_error_and_saves_nothing`
- `test_unknown_species_shows_error_and_saves_nothing`
- `test_date_without_four_digit_year_saves_nothing`

### Command

Run from the main project folder:

```bash
python -m pytest -v
```

### Failing condition

`test_date_without_four_digit_year_saves_nothing` failed for the dates `20260-08-01` and `26-08-01`:

```text
AssertionError: 302 != 200
SUBFAILED(sighting_date='20260-08-01') tests/test_sightings.py::SightingFormTests::test_date_without_four_digit_year_saves_nothing
SUBFAILED(sighting_date='26-08-01') tests/test_sightings.py::SightingFormTests::test_date_without_four_digit_year_saves_nothing
```

The app returned a redirect (302), which meant it accepted and saved the sighting, instead of showing the form again with an error (200). The code allowed years that were not four digits long.

### Fix and passing result

The date check in `sightings.py` was changed to require the `YYYY-MM-DD` format. An invalid date now shows "Date must be in YYYY-MM-DD format." and saves nothing.

```text
============================= 13 passed in 0.49s ==============================
```

### What the tests establish

A user can log a shark sighting into the database, and the form has checks that make sure the fields are filled out correctly. Optional fields can be left blank (normal case), and missing or invalid input shows an error and saves nothing (error cases).

### What remains untested or incomplete

- A location made up of only numbers is still accepted and is not tested.
- Editing and deleting sightings are not built or tested.
- Species search, species pages, and the map are not built yet.
