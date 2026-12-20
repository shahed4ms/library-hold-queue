# Library Hold Queue

A small library can use this CLI to track simulated book holds and serve waiting patrons in arrival order. It stores queues across invocations and keeps each book's holds separate.

## Skills demonstrated

Python CLI design and SQLite transactions. A unique constraint prevents duplicate active holds. One SQL statement removes and returns the oldest hold for a book, so selection and removal happen together.

## Setup and sample

Use Python 3.10 or newer with SQLite 3.35 or newer. Check the bundled SQLite version with `python3 -c "import sqlite3; print(sqlite3.sqlite_version)"`. No Python packages are required.

Run from the repository root with a fresh database path. These identifiers are synthetic.

```sh
python3 holds.py demo.sqlite add BOOK-101 PATRON-B
python3 holds.py demo.sqlite add BOOK-101 PATRON-A
python3 holds.py demo.sqlite serve BOOK-101
python3 -m unittest -v
```

The first three commands print:

```text
Hold added
Hold added
PATRON-B
```

## Limitations

This is a local simulation. It does not track copy availability, loans, cancellations, or patron notifications. Identifiers are case-sensitive and queue order follows successful insertion order.

## Resume bullet

Built a Python and SQLite CLI for persistent FIFO book holds. Verified ordering across separate CLI invocations and confirmed that duplicate requests preserve the original queue position.
