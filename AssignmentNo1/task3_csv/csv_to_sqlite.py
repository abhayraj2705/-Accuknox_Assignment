"""
Task 3: Read users (name, email) from a CSV file and insert them into SQLite.

Run from the AssignmentNo1 folder:
    python task3_csv/csv_to_sqlite.py
"""

import csv
import os
import re
import sqlite3

CSV_PATH = "task3_csv/users.csv"
DB_PATH = "output/users.db"

# Basic email check: something@something.something (not a full email standard check)
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def read_csv(path):
    """Read the CSV file and return a list of rows (each row is a dict)."""
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def clean_row(row):
    """Remove extra spaces and make the email lowercase."""
    name = (row.get("name") or "").strip()
    email = (row.get("email") or "").strip().lower()
    return name, email


def is_valid_email(email):
    return re.match(EMAIL_PATTERN, email) is not None


def create_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
        """
    )


def insert_users(conn, rows):
    """Validate and insert rows one by one, counting what happened."""
    counts = {"inserted": 0, "invalid_email": 0, "blank_name": 0, "duplicate": 0}

    for row in rows:
        name, email = clean_row(row)

        if name == "":
            print(f"Skipped (blank name): {email}")
            counts["blank_name"] += 1
            continue

        if not is_valid_email(email):
            print(f"Skipped (invalid email): {name} -> {email}")
            counts["invalid_email"] += 1
            continue

        # ? placeholders keep the query safe from SQL injection
        cursor = conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email)
        )
        if cursor.rowcount == 1:
            counts["inserted"] += 1
        else:
            print(f"Skipped (duplicate email): {name} -> {email}")
            counts["duplicate"] += 1

    conn.commit()
    return counts


def show_users(conn):
    """Print every user stored in the database."""
    rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    print()
    print(f"{'ID':<4} | {'NAME':<20} | EMAIL")
    print("-" * 60)
    for user_id, name, email in rows:
        print(f"{user_id:<4} | {name:<20} | {email}")
    print("-" * 60)
    print(f"Total users in database: {len(rows)}")


def main():
    os.makedirs("output", exist_ok=True)

    rows = read_csv(CSV_PATH)
    print(f"Read {len(rows)} rows from {CSV_PATH}")

    conn = sqlite3.connect(DB_PATH)
    create_table(conn)
    counts = insert_users(conn, rows)

    skipped = len(rows) - counts["inserted"]
    print()
    print(
        f"Read {len(rows)} | Inserted {counts['inserted']} | Skipped {skipped} "
        f"({counts['invalid_email']} invalid email, {counts['blank_name']} blank name, "
        f"{counts['duplicate']} duplicate)"
    )

    show_users(conn)
    conn.close()


if __name__ == "__main__":
    main()
