"""
Task 1: Fetch books from a REST API, store them in SQLite, and display them.

API used: Open Library Search API (free, no key needed)
Run from the AssignmentNo1 folder:
    python task1_books/books_api_to_sqlite.py
"""

import os
import sqlite3

import requests

API_URL = "https://openlibrary.org/search.json?q=python&limit=20"
DB_PATH = "output/books.db"


def fetch_books(url):
    """Call the API and return the list of raw book items."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # raise an error for 4xx / 5xx status codes
        data = response.json()
        return data.get("docs", [])
    except requests.RequestException as error:
        print(f"Could not fetch books from the API: {error}")
        return []


def clean_book(item):
    """Turn one raw API item into a (title, author, year) tuple, or None to skip it."""
    title = item.get("title")
    if not title:
        return None

    authors = item.get("author_name")
    if authors:
        author = ", ".join(authors)
    else:
        author = "Unknown"  # not None, so the UNIQUE rule still blocks duplicates

    year = item.get("first_publish_year")  # may be None, that's fine
    return (title, author, year)


def create_table(conn):
    """Create the books table if it does not exist yet."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER,
            UNIQUE(title, author)
        )
        """
    )


def save_books(conn, books):
    """Insert books, skipping ones already saved. Returns how many were new."""
    new_count = 0
    for title, author, year in books:
        # ? placeholders keep the query safe from SQL injection
        cursor = conn.execute(
            "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            (title, author, year),
        )
        if cursor.rowcount == 1:
            new_count += 1
    conn.commit()
    return new_count


def show_books(conn):
    """Read the books back FROM THE DATABASE and print them as a table."""
    rows = conn.execute(
        "SELECT title, author, publication_year FROM books ORDER BY publication_year"
    ).fetchall()

    print()
    print(f"{'TITLE':<45} | {'AUTHOR':<30} | YEAR")
    print("-" * 85)
    for title, author, year in rows:
        year_text = year if year is not None else "N/A"
        print(f"{title[:45]:<45} | {author[:30]:<30} | {year_text}")
    print("-" * 85)
    print(f"Total books in database: {len(rows)}")


def main():
    os.makedirs("output", exist_ok=True)

    print("Fetching books from Open Library...")
    raw_items = fetch_books(API_URL)
    print(f"Received {len(raw_items)} items from the API")

    books = []
    for item in raw_items:
        book = clean_book(item)
        if book is not None:
            books.append(book)

    conn = sqlite3.connect(DB_PATH)
    create_table(conn)
    new_count = save_books(conn, books)
    print(f"Saved {new_count} new books (already existing books were skipped)")
    show_books(conn)
    conn.close()


if __name__ == "__main__":
    main()
