"""Shark Data Flask app."""

import os

from flask import Flask

import db
import shark_map
import sightings
import zone_sources


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "shark_data.db"),
    )
    # Tests pass their own settings (such as a temporary DATABASE path)
    if test_config is not None:
        app.config.from_mapping(test_config)

    # Make sure the instance folder (where the .db file lives) exists
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    zone_sources.init_app(app)
    app.register_blueprint(sightings.bp)
    app.register_blueprint(shark_map.bp)
    return app
