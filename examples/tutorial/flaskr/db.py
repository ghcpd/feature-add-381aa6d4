import sqlite3
from datetime import datetime

import click
from flask import current_app
from flask import g


def _close_connection(conn):
    """Close a database connection. Used as a resource cleanup callback."""
    conn.close()


def get_db():
    """Connect to the application's configured database. The connection
    is unique for each request and will be reused if this is called
    again.

    The connection is registered as a managed resource on ``g`` so that
    it is automatically closed when the application context ends.
    """
    if "db" not in g:
        conn = sqlite3.connect(
            current_app.config["DATABASE"], detect_types=sqlite3.PARSE_DECLTYPES
        )
        conn.row_factory = sqlite3.Row
        g.set_resource("db", conn, _close_connection)

    return g.db


def close_db(e=None):
    """If this request connected to the database, close the
    connection.

    When the connection was opened via :func:`get_db`, the cleanup
    callback registered through ``g.set_resource`` will handle closing
    automatically when popped.
    """
    g.pop("db", None)


def init_db():
    """Clear existing data and create new tables."""
    db = get_db()

    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """Clear existing data and create new tables."""
    init_db()
    click.echo("Initialized the database.")


sqlite3.register_converter("timestamp", lambda v: datetime.fromisoformat(v.decode()))


def init_app(app):
    """Register database functions with the Flask app. This is called by
    the application factory.
    """
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
