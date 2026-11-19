# AI Usage

## Purpose

This document records how AI was used while building the Shark Data project. AI helped with planning, drafting, and reviewing, but I made all of the engineering decisions and the project ideas are my own.

## Tools Used

- Claude (chat)
- Claude Code (a small amount in Sprint 1, more in Sprints 2 and 3)

## Sprint 1 Use

AI helped me draft and write the project documentation and starter code, based on my own ideas.

**Written from guiding questions**

Claude asked me guiding questions using my instructor's example as the format, I answered them, and it drafted each file from my answers:

- `README.md`
- `docs/project-vision.md`
- `docs/requirements.md`
- `docs/architecture.md` 

**Mostly written by AI**

- `AGENTS.md`

**Starter code**

- `schema.sql`
- `seed.sql`
- `db.py`
- `app.py`

AI also pointed out issues to address later:

- The schema stores a single maximum length, but the requirements call for ranges (min/max).
- There is no zones table for the map yet.

These have not been fixed yet and are planned for a later sprint.

## Student Review

Before accepting AI-assisted work, I reviewed it and made changes:

- I removed a few AI-written lines, such as some items in the out-of-scope list, that did not match what I wanted.
- The first architecture draft was too complicated, so I asked for a simpler version that matched the example.
- I compared the documents with my instructor's example repository and read through them to make sure they made sense and matched my project.

## Sprint 2 Use: AI Implementation Review

This section is the Sprint 2 AI implementation review for the feature slice (logging and listing shark sightings).

### AI Implementation Assistance

I used **Claude (chat)** and **Claude Code** during Sprint 2. AI helped me:

- Write the sighting routes and validation in `sightings.py`.
- Write the sighting form and list templates in `templates/sightings/`.
- Write the automated tests in `tests/test_sightings.py`.
- Fix gaps the tests found, such as dates without a four-digit year.

### AI Engineering Review

I did not review the AI's code line by line. I gave it a general look over, because there was a lot of code and I did not fully understand all of it yet. Instead of editing the code by hand, I asked Claude to make the changes I wanted.

I relied mainly on the tests and on using the app myself to judge whether the code worked. When I found a problem, I had the AI write a test for it first, confirmed the test failed, and then had it change the code until the test passed.

The main change I asked for: one of the AI's first tests allowed numbers written in scientific notation (like `1e5`) for the estimated length. I did not want that, so I had the AI change the test to reject it and then update the code to match.

### Accepted Suggestion

I accepted most of the tests the AI generated at first, along with its structure for the form: checking each field on the server and showing the form again with error messages instead of saving bad data. These matched the requirement that an invalid sighting must never be saved.

### Rejected / Postponed Suggestion

Claude wanted to add many more test cases on top of the ones we already had. I said no for now. The slice does not need every possible case covered yet, and the list of cases was going to keep growing. I chose to keep the tests focused on the main normal and error cases, and to record the remaining edge cases in [manual verification](manual-verification.md) to handle in a later sprint.

Also postponed from Sprint 1: AI pointed out that the schema stores a single maximum length instead of a range, and that there is no zones table for the map yet. These are planned for a later sprint.

### Manual Verification After AI Review

After making the AI's changes, I:

- Ran the automated tests with `python -m pytest -v` (13 passed).
- Re-ran the manual checks in [manual verification](manual-verification.md): viewing the list, adding a valid sighting, submitting a blank location, a bad date, and `1e5` as the length, and checking that data stayed after a restart. All of these behaved as expected.

The manual checks also found issues the tests did not cover (dates like `0026-08-01` and `2026-45-90` are accepted, and a location of only numbers is accepted). These are recorded for a later sprint.

### Engineering Responsibility Statement

AI helped write the code and tests for this slice, but I decided what the feature should do, which suggestions to accept or reject, and when the slice was ready to merge. I checked the result through automated tests and my own manual testing. Because I did not review every line of the AI's code, I know I need to keep learning how it works so I can explain and maintain it. The final code, documentation, commits, and submitted repository are my responsibility.

## Sprint 3 Use: Mid-Sprint Checkpoint

**What AI contributed:** Claude Code wrote the date check in `src/sightings.py` and the tests for it in `tests/test_sightings.py`.

**Decision:** Claude suggested two tests: one for impossible dates and one for a real leap day (`2024-02-29`). I accepted the impossible-date test. I rejected the leap-day test because I didn't think it was necessary yet, and I removed it.

**How I verified it:** I went to the app and manually tried logging invalid dates. At first they still saved. The cause was an old Flask server that was still running the code from before the change. After I stopped it and restarted the app, the invalid dates were rejected with the new error message. I also ran the automated tests with `python -m pytest -v`.

## Sprint 3 Use: Consequential AI Contribution

### What the AI recommended

The mid-sprint checkpoint's next step was to make sure a location is a real location. I expected that to mean rejecting text like `12345`. Claude Code recommended going further. It suggested checking place names against OpenStreetMap's free Nominatim service, which says whether a place exists and gives back its latitude and longitude. It also suggested accepting typed coordinates without a lookup, and saving the latitude and longitude with every sighting.

This was a consequential recommendation because it:

- added the app's first outside service (`src/geocoder.py`), so logging a sighting with a place name now needs internet;
- changed the database (new `latitude` and `longitude` columns), which means older databases have to be rebuilt with `init-db`;
- changed what counts as a valid sighting.

### How I reviewed it

I did not review the code in `src/geocoder.py` or the new location checks line by line. I reviewed the recommendation by its results: I ran the automated tests and tried the form myself in the browser with good and bad locations to see whether it behaved the way I wanted. I did not check the rest separately, such as whether it added new dependencies or anything else.

### Decision: accepted

I accepted the recommendation as it was. I plan to refine it later. When I tested it, I could still enter some names that don't seem like real places, because OpenStreetMap recognizes a lot of names (such as streets and businesses) that aren't places where you would see a shark. This is listed as a known limitation in the README and as deferred work in the requirements.

### How I verified it

- I ran the automated tests with `python -m pytest -v`: **23 passed, 28 subtests passed in 1.77s.** The location tests cover place names, typed coordinates, junk input, made-up places, out-of-range coordinates, a lookup outage, and that the right latitude and longitude are saved.
- I re-ran `flask --app src/app init-db` to add the new columns, then tested in the browser. A fake place name and out-of-range coordinates were rejected with the right messages, and valid coordinates were accepted and saved.

## Sprint 4 Use: Consequential AI Contribution

### What the AI suggested

Claude Code helped generate tests for gaps in my testing, and then helped debug a bug that came up from those tests. One of the new tests found that `lookup_place()` in `src/geocoder.py` crashed when the lookup service sent back a result with no coordinates.

### Why it mattered

The tests covered parts of the code that could affect the user. The bug made the lookup crash, so the user would see an error page instead of the "Couldn't check the location right now" message. Fixing it made my app more reliable.

### Decision: accepted

I reviewed and then accepted the tests and the bug fix that Claude recommended. The fix turns a result with no coordinates into a `GeocoderUnavailable` error, which the form already handles.

### Risks and assumptions

I couldn't be sure AI-written tests checked the right thing, so I checked some of them by hand. The fact that one test failed showed they weren't just written to pass.

### How I verified it

The tests revealed a bug, and the fix Claude proposed fixed it. I ran `python -m pytest`: before the fix, 36 of 37 tests passed, and after the fix, all 37 passed. I also manually verified some of the tests myself, for the ones I knew how to check.
