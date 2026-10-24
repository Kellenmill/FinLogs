# Manual Verification

## Purpose

This document records the manual checks I ran on the Sprint 2 feature slice (logging and listing shark sightings) by using the app in a browser. It complements the automated tests in `tests/test_sightings.py`.

## Setup

1. Installed dependencies with `pip install -r requirements.txt`.
2. Reset the database with `flask --app src/app init-db`.
3. Started the app with `flask --app src/app run` and opened <http://localhost:5000/sightings/>.

## Actions, Expected Results, and Observed Results

| # | Action performed | Expected result | Observed result | Pass? |
|---|---|---|---|---|
| 1 | Opened `/sightings/` | The list shows the starter sightings from `seed.sql` | The seeded sightings were shown | Yes |
| 2 | Clicked **Add a sighting**, filled in a valid species, date, and location, and submitted | Redirect to the sightings list, with the new sighting shown | Redirected to the list and the new sighting was shown | Yes |
| 3 | Submitted the form with the location left blank | Not saved; an error asks for the location | The browser showed "Please fill out this field" and nothing was saved | Yes |
| 4 | Submitted the date `20260-08-01` | Not saved; an error explains the date format | Nothing was saved and the form showed "Date must be in YYYY-MM-DD format." | Yes |
| 5 | Submitted `1e5` as the estimated length | Not saved; an error says the length must be a plain number | Nothing was saved and the browser showed an error saying the format was not accepted, with a hint for what to enter | Yes |
| 6 | Stopped the app, started it again, and reopened `/sightings/` | The sighting from step 2 is still there | The sighting was still there | Yes |

## Issues Found

- **Location accepts any text.** A location made of only numbers is accepted and saved.
- **Year is not range-checked.** A date like `0026-08-01` is accepted, because the check only looks for four digits.
- **Month and day are not checked.** A date like `2026-45-90` matches the `YYYY-MM-DD` pattern and is accepted, even though it is not a real date.
- **Many possible bad inputs.** There are a lot of ways input can go wrong, and not all of them are tested or handled yet.

None of these stop the feature slice from working for normal use, so they are recorded here to fix in a later sprint (for example, by checking that the date is a real calendar date).

## Engineering Conclusion

The sighting slice works end to end: the form saves valid sightings to the database, rejects the main kinds of invalid input, shows them on the sightings list, and keeps them after a restart. The issues found are edge cases in validation, not failures of the main flow. The prototype does not need to be perfect for Sprint 2, so I consider the slice ready to merge into `main`, with the date and location validation issues recorded for a later sprint.
