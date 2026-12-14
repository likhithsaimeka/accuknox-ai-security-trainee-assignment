# Tests for Task 1. They use an in-memory database (":memory:"), so books.db is never touched,
# and they don't call the API.
import sqlite3

import books


def make_cursor():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    books.create_table(cur)
    return cur


def test_saving_twice_does_not_duplicate():
    cur = make_cursor()
    data = [{"key": "/works/1", "title": "Book A", "author_name": ["X", "Y"], "first_publish_year": 2020}]

    assert books.save_books(cur, data) == (1, 0, 0)    # (new, already saved, skipped)
    assert books.save_books(cur, data) == (0, 1, 0)
    assert cur.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 1


def test_missing_fields():
    cur = make_cursor()
    data = [
        {"key": "/works/2", "title": "No authors, no year"},
        {"title": "No id"},
    ]

    assert books.save_books(cur, data) == (1, 0, 1)
    # missing authors and year are saved as NULL (None in Python), not "" or 0
    assert cur.execute("SELECT authors, year FROM books").fetchone() == (None, None)
