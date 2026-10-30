# Sprint Status

## Current Sprint

Sprint 3 is in progress.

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
