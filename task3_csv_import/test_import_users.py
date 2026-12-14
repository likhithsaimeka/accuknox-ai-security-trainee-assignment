# Tests for Task 3. tmp_path is a temporary folder that pytest gives each test,
# so the real users.csv and users.db are never touched.
import sqlite3

import import_users


def test_email_check():
    assert import_users.is_valid_email("aarav@example.com")
    assert not import_users.is_valid_email("aarav.example.com")     # no @
    assert not import_users.is_valid_email("aarav@@example.com")    # two @
    assert not import_users.is_valid_email("aarav@example")         # no dot after @
    assert not import_users.is_valid_email("aa rav@example.com")    # space


def test_mask_email():
    assert import_users.mask_email("aarav@example.com") == "a*****@example.com"


def test_import_skips_bad_rows_and_duplicates(tmp_path):
    csv_file = tmp_path / "users.csv"
    csv_file.write_text("name,email\nAarav,Aarav@Example.com\nCopy,aarav@example.com\nBad,not-an-email\n")
    cur = sqlite3.connect(":memory:").cursor()
    import_users.create_table(cur)

    inserted, skipped = import_users.import_users(cur, csv_file)
    assert inserted == 1
    assert skipped == [(3, "email is already saved"), (4, "email is not valid")]

    inserted, skipped = import_users.import_users(cur, csv_file)    # second run
    assert inserted == 0


def test_excel_csv_with_bom(tmp_path):
    # Excel's "CSV UTF-8" files start with an invisible BOM mark
    csv_file = tmp_path / "excel.csv"
    csv_file.write_bytes(b"\xef\xbb\xbfname,email\r\nAarav,aarav@example.com\r\n")
    cur = sqlite3.connect(":memory:").cursor()
    import_users.create_table(cur)

    inserted, skipped = import_users.import_users(cur, csv_file)
    assert inserted == 1
    assert skipped == []
