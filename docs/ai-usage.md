# AI Usage

## Purpose

This document records how AI was used while building the Shark Data project. AI helped with planning, drafting, and reviewing, but I made all of the engineering decisions and the project ideas are my own.

## Tools Used

- Claude (chat)
- Claude Code (a small amount)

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

## Engineering Responsibility

The final project definition, requirements, architecture choices, commits, and submitted repository evidence are my responsibility.
