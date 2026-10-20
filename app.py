"""Shark Data Flask app. Routes will be added later."""

import os

from flask import Flask

import db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "shark_data.db"),
    )

    # Make sure the instance folder (where the .db file lives) exists
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    return app
