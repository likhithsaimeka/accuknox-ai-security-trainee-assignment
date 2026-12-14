# Task 3: read users (name, email) from a CSV file and insert them into SQLite.
#
# Run (works from any folder):
#     python task3_csv_import/import_users.py              (reads users.csv next to this script)
#     python task3_csv_import/import_users.py other.csv    (or any CSV with name,email columns)
import csv
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent    # files are found next to this script, wherever you run it from
DEFAULT_CSV = HERE / "users.csv"
DB_FILE = HERE / "users.db"


def is_valid_email(email):
    # Simple check, not a perfect one: no spaces, exactly one @,
    # something before the @, and a dot somewhere after it.
    if " " in email or email.count("@") != 1:
        return False
    before, after = email.split("@")
    return len(before) > 0 and "." in after


def mask_email(email):
    # Emails are personal data, so don't print them in full: aarav@example.com -> a*****@example.com
    before, after = email.split("@")
    return before[0] + "*****@" + after


def create_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY,
            name  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE    -- one user per email
        )
    """)


def import_users(cur, csv_file):
    inserted, skipped = 0, []
    # utf-8-sig: Excel puts an invisible mark (BOM) at the start of CSV files. Plain utf-8 would
    # keep it, and the first header would become "\ufeffname" instead of "name".
    with open(csv_file, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)                         # each row becomes a dict using the header
        for line_no, row in enumerate(reader, start=2):    # start=2 because line 1 is the header
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()   # lowercase, so A@X.com = a@x.com

            if not name:
                skipped.append((line_no, "name is missing"))
                continue
            if not email:
                skipped.append((line_no, "email is missing"))
                continue
            if not is_valid_email(email):
                skipped.append((line_no, "email is not valid"))
                continue

            cur.execute("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email))
            if cur.rowcount == 1:
                inserted += 1
            else:
                skipped.append((line_no, "email is already saved"))
    return inserted, skipped


def show_users(cur):
    cur.execute("SELECT id, name, email FROM users ORDER BY id")
    rows = cur.fetchall()
    print(f"\n{'ID':<4}{'NAME':<18}EMAIL")
    print("-" * 45)
    for user_id, name, email in rows:
        print(f"{user_id:<4}{name:<18}{mask_email(email)}")
    print(f"\n{len(rows)} users in {DB_FILE.name}")


def main():
    csv_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CSV

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    create_table(cur)
    try:
        inserted, skipped = import_users(cur, csv_file)
    except FileNotFoundError:
        print(f"File not found: {csv_file}")
        raise SystemExit(1)
    except UnicodeDecodeError:
        print(f"Could not read {csv_file}. In Excel, save it as 'CSV UTF-8'.")
        raise SystemExit(1)
    conn.commit()

    print(f"Inserted: {inserted}   Skipped: {len(skipped)}")
    for line_no, reason in skipped:
        print(f"  line {line_no}: {reason}")
    show_users(cur)
    conn.close()


if __name__ == "__main__":
    main()
