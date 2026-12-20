"""Manage a local simulation of a library hold queue."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS holds (
    id INTEGER PRIMARY KEY,
    book TEXT NOT NULL,
    patron TEXT NOT NULL,
    UNIQUE (book, patron)
)
"""


def enqueue(db, book, patron):
    result = db.execute(
        "INSERT INTO holds (book, patron) VALUES (?, ?) "
        "ON CONFLICT (book, patron) DO NOTHING",
        (book, patron),
    )
    return "Hold added" if result.rowcount else "Hold already queued"


def serve(db, book):
    # A single write statement selects and removes the oldest hold atomically.
    row = db.execute(
        "DELETE FROM holds WHERE id = "
        "(SELECT id FROM holds WHERE book = ? ORDER BY id LIMIT 1) "
        "RETURNING patron",
        (book,),
    ).fetchone()
    return row[0] if row else "No holds"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    add = actions.add_parser("add", help="queue a hold")
    add.add_argument("book")
    add.add_argument("patron")
    next_hold = actions.add_parser("serve", help="remove and print the oldest hold")
    next_hold.add_argument("book")
    args = parser.parse_args()
    book = args.book.strip()
    patron = args.patron.strip() if args.action == "add" else None
    if not book or patron == "":
        parser.error("book and patron identifiers must be nonempty")

    try:
        with closing(sqlite3.connect(args.database)) as db, db:
            db.execute(SCHEMA)
            message = enqueue(db, book, patron) if args.action == "add" else serve(db, book)
    except sqlite3.Error as error:
        parser.error(str(error))
    print(message)


if __name__ == "__main__":
    main()
