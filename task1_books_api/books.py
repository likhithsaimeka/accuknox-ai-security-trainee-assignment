# Task 1: get books from a REST API, save them in SQLite, then show them from the database.
#
# API: Open Library search (free, no key needed)
# Run (works from any folder):
#     python task1_books_api/books.py                       (searches "cyber security")
#     python task1_books_api/books.py "network security"    (or any other search)
import sqlite3
import sys
from pathlib import Path

import requests

API_URL = "https://openlibrary.org/search.json"
DB_FILE = Path(__file__).parent / "books.db"    # next to this script, wherever you run it from
DEFAULT_SEARCH = "cyber security"
LIMIT = 10


def fetch_books(search):
    params = {"q": search, "limit": LIMIT, "fields": "key,title,author_name,first_publish_year"}
    try:
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("Could not connect to the API. Check your internet connection.")
        raise SystemExit(1)
    except requests.exceptions.RequestException as error:
        print("API request failed:", error)
        raise SystemExit(1)
    return response.json().get("docs", [])


def create_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id      INTEGER PRIMARY KEY,
            ol_key  TEXT NOT NULL UNIQUE,   -- Open Library's own id for the book
            title   TEXT NOT NULL,
            authors TEXT,                   -- all authors in one text, e.g. "A, B"
            year    INTEGER                 -- NULL when the API has no year
        )
    """)


def save_books(cur, books):
    new, already_saved, skipped = 0, 0, 0
    for book in books:
        key = book.get("key")
        title = book.get("title")
        if not key or not title:
            skipped += 1
            continue

        # author_name is a list, so join it into one string. No authors -> NULL.
        authors = ", ".join(book.get("author_name", [])) or None
        # missing year stays None, which SQLite saves as NULL (not 0, that would mean year 0)
        year = book.get("first_publish_year")

        cur.execute(
            "INSERT OR IGNORE INTO books (ol_key, title, authors, year) VALUES (?, ?, ?, ?)",
            (key, title, authors, year),
        )
        if cur.rowcount == 1:
            new += 1
        else:
            already_saved += 1
    return new, already_saved, skipped


def show_books(cur):
    cur.execute("SELECT title, authors, year FROM books ORDER BY year")
    rows = cur.fetchall()

    print(f"{'TITLE':<40}  {'AUTHORS':<25}  YEAR")
    print("-" * 73)
    for title, authors, year in rows:
        print(f"{title[:40]:<40}  {(authors or 'unknown')[:25]:<25}  {year or '-'}")
    print(f"\n{len(rows)} books in {DB_FILE.name}")


def main():
    search = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SEARCH
    print(f'Searching Open Library for "{search}"...')
    books = fetch_books(search)
    if not books:
        print("No books found.")
        return

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    create_table(cur)
    new, already_saved, skipped = save_books(cur, books)
    conn.commit()
    print(f"Got {len(books)} books: {new} new, {already_saved} already saved, "
          f"{skipped} skipped (no id or title)\n")

    show_books(cur)    # read back from the database, not from the API response
    conn.close()


if __name__ == "__main__":
    main()
