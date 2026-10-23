"""SQLite helpers for the Shark Data app (based on the Flask tutorial pattern)."""

import sqlite3

import click
from flask import current_app, g


def get_db():
    """Return the SQLite connection for the current request, opening it if needed."""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        # SQLite leaves foreign key checks off unless enabled on each connection
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    """Close the connection at the end of the request, if one was opened."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Recreate the tables from schema.sql and load starter data from seed.sql."""
    db = get_db()
    for filename in ("schema.sql", "seed.sql"):
        with current_app.open_resource(filename) as f:
            db.executescript(f.read().decode("utf8"))
    db.commit()


@click.command("init-db")
def init_db_command():
    """Clear existing data, create new tables, and load seed data."""
    init_db()
    click.echo("Initialized the database.")


def init_app(app):
    """Register database functions with the Flask app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
