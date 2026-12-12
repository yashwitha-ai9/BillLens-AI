
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "bill_history.db"


def initialise_history():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                previous_amount REAL,
                current_amount REAL,
                amount_change REAL,
                previous_units REAL,
                current_units REAL,
                units_change REAL
            )
        """)
        connection.commit()


def save_comparison(previous, current, comparison):
    initialise_history()

    amount = comparison.get("amount", {})
    units = comparison.get("units", {})

    previous_amount = previous.get("amount")
    current_amount = current.get("amount")
    previous_units = previous.get("units")
    current_units = current.get("units")

    # Avoid storing incomplete comparisons.
    if amount.get("difference") is None:
        return False

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO comparisons (
                created_at,
                previous_amount,
                current_amount,
                amount_change,
                previous_units,
                current_units,
                units_change
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%d %b %Y, %I:%M %p"),
            previous_amount,
            current_amount,
            amount.get("difference"),
            previous_units,
            current_units,
            units.get("difference")
        ))
        connection.commit()

    return True


def get_history():
    initialise_history()

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("""
            SELECT * FROM comparisons
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]


def clear_history():
    initialise_history()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("DELETE FROM comparisons")
        connection.commit()
