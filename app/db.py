import sqlite3
from pathlib import Path

import click
from flask import current_app, g

SCHEMA_FILE = Path(__file__).parent / "schema.sql"
SEED_FILE = Path(__file__).parent / "seed.sql"


def get_db():
    """One connection per request, stored on flask's `g`."""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        # sqlite ignores foreign keys unless you ask for them, which cost me
        # an afternoon of wondering why deletes were not cascading.
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(with_seed=False):
    db = get_db()
    db.executescript(SCHEMA_FILE.read_text())
    if with_seed:
        db.executescript(SEED_FILE.read_text())
    db.commit()


@click.command("init-db")
@click.option("--seed", is_flag=True, help="Also insert demo rows.")
def init_db_command(seed):
    init_db(with_seed=seed)
    click.echo("Database ready." + (" Demo data inserted." if seed else ""))


def register(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
