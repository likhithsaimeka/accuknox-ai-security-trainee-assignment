# AccuKnox assignment: AI Security Engineer Trainee

Likhith Sai Meka, Junior Security Software Engineer at Cycops Business Solutions, Hyderabad

This repository contains my answers for all three problem statements. The code is written in Python and uses SQLite to store the data.

## Setup

```bash
git clone https://github.com/likhithsaimeka/accuknox-ai-security-trainee-assignment.git
cd accuknox-ai-security-trainee-assignment
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

I used Python 3.9 on macOS. All the commands below are run from the main folder of the repository. Each script finds its files using its own location (`Path(__file__).parent`), so it also works if you run it from a different folder.

I also added 7 small tests. They do not need internet or a running server:

```bash
pytest
```

---

## Problem Statement 1

### Task 1: Books from an API into SQLite

[`task1_books_api/books.py`](task1_books_api/books.py) gets books from the [Open Library search API](https://openlibrary.org/dev/docs/api/search), saves them in `books.db`, and then reads them back **from the database** and prints them. I print the books from the database and not from the API response, because this shows that the saving actually worked.

```bash
python task1_books_api/books.py                        # searches "cyber security"
python task1_books_api/books.py "network security"     # or any other search
```

Output:

```
Searching Open Library for "cyber security"...
Got 10 books: 10 new, 0 already saved, 0 skipped (no id or title)

TITLE                                     AUTHORS                    YEAR
-------------------------------------------------------------------------
Cyber Security                            Edward Amoroso             2006
Cyber Security                            Nina Godpole, Sunit Belap  2011
Cyber security policy guidebook           Jennifer L. Bayuk          2012
Cyber Security                            Martti Lehto, Pekka Neitt  2015
Cyber Security                            David Sutton               2017
Cyber Security                            Helen Wong MBE             2018
The NICE Cyber Security Framework         Izzat Alsmadi              2019
Cyber Security Education                  Greg Austin                2020
Cyber Security : Learn about Cyber Secur  Merle Layher               2021
Cyber Security : a Practitioner's Guide   SUTTON                     2023

10 books in books.db
```

When I run it again, it prints `0 new, 10 already saved`, and the table still has 10 books.

Decisions I made:

- **Open Library API:** It is free, it does not need an API key, and it gives the title, authors, and first publish year.
- **The unique key is the Open Library id, not the title:** The output shows why. Five different books have the same title, "Cyber Security". I used `UNIQUE` on the id with `INSERT OR IGNORE`, so running the script two times does not create duplicates.
- **Authors:** The API sends the authors as a list. A list cannot go into one SQLite column, so I join the names into one text ("A, B"). A separate authors table would be the more correct design, but for this task one column is simple and enough.
- **Missing data:** If the year is missing, I save `NULL` and not `0`, because 0 would mean the year 0. It is shown as `-`. Missing authors are shown as `unknown`. A book without an id or a title is skipped and counted.
- **Long titles:** Titles are cut to 40 characters only when printing, so the table stays in line. The full title is saved in the database.
- **Errors:** The request has a timeout and checks the status code. If there is no internet or the API sends a bad response, the script prints a short message instead of crashing.

How I tested it: I ran it two times (no duplicates), searched for a word that does not exist (`python task1_books_api/books.py zzzzqqq` prints "No books found."), and ran it without internet and with a wrong URL. Both gave a clear error message.

### Task 2: Student scores from an API, average, bar chart

There is no public API for student test scores, so I created my own data ([`scores.json`](task2_scores_chart/scores.json), 12 students) and served it with Python's built-in web server. The script [`scores_chart.py`](task2_scores_chart/scores_chart.py) fetches the data over HTTP in the same way it would call any other API. Then it calculates the average and saves a bar chart.

```bash
# terminal 1: serves scores.json at http://127.0.0.1:8000/scores.json
python -m http.server 8000 --bind 127.0.0.1 --directory task2_scores_chart

# terminal 2
python task2_scores_chart/scores_chart.py
```

Output:

```
Got 12 records from the API
  skipped Rohan: score 120 is not between 0 and 100
  note Meera: score came as text, used it as 88
  skipped Ishaan: no score
  skipped Priya: score is not a number ('absent')

Valid scores: 9
Average score: 75.78
Highest: Sara (98)   Lowest: Vikram (47)
Chart saved as task2_scores_chart/scores_chart.png
```

![Student test scores](task2_scores_chart/scores_chart.png)

Decisions I made:

- **Data source:** Serving a JSON file with `python -m http.server` was the simplest way to get a real HTTP API without installing anything extra. If the server is not running, or it is serving the wrong folder, the script prints the correct command to start it.
- **Server safety:** By default, `http.server` listens on all network interfaces. This means anyone on the same Wi-Fi could open it. `--bind 127.0.0.1` makes sure only this computer can reach it, and `--directory task2_scores_chart` makes sure it only serves that one folder and not the whole repository.
- **Bad data on purpose:** Real data is never fully clean, so I added 4 bad records to test the script. My rules are: a missing score, a score that is not a number, or a score outside 0 to 100 is skipped and printed with the reason. A number sent as text (`"88"`) is converted and used, with a note.
- **Average:** The sum of the valid scores divided by the number of valid scores (682 / 9 = 75.78, I also checked this by hand). The script checks for an empty list first, so it never divides by zero.
- **Chart:** One bar for each student, the average as a red dashed line, and the y-axis fixed from 0 to 100, so small differences do not look bigger than they are.

### Task 3: CSV of users into SQLite

[`task3_csv_import/import_users.py`](task3_csv_import/import_users.py) reads [`users.csv`](task3_csv_import/users.csv), checks every row, saves the valid rows in `users.db`, and prints which rows were skipped and the reason for each.

```bash
python task3_csv_import/import_users.py                # reads task3_csv_import/users.csv
python task3_csv_import/import_users.py other.csv      # or another CSV with name,email columns
```

Output:

```
Inserted: 6   Skipped: 5
  line 6: email is missing
  line 7: email is not valid
  line 8: name is missing
  line 10: email is already saved
  line 11: email is not valid

ID  NAME              EMAIL
---------------------------------------------
1   Aarav Sharma      a*****@example.com
2   Diya Patel        d*****@example.com
3   Rohan Reddy       r*****@example.com
4   Ananya Iyer       a*****@example.com
5   Priya Menon       p*****@example.com
6   Kavya Krishnan    k*****@example.org

6 users in users.db
```

When I run it again, it inserts 0 rows, because every email is already saved.

Decisions I made:

- **Bad rows on purpose:** The sample CSV has extra spaces, an email in mixed case, a missing email, a missing name, two invalid emails, and the same email two times in different case.
- **Cleaning:** Spaces are removed from both fields, and emails are changed to lowercase, because `Priya.Menon@x.com` and `priya.menon@x.com` are the same person.
- **Email check:** No spaces, exactly one `@`, something before it, and a dot after it. This is a simple check, not a perfect one. The only real way to know an email works is to send a message to it.
- **The unique key is the email, not the name:** Two people can have the same name, but an email belongs to only one person. `UNIQUE` with `INSERT OR IGNORE` means there are no duplicates, even if the script runs two times.
- **Line numbers:** The report shows the line number of each skipped row, so it is easy to find and fix that row in the file.
- **CSV files from Excel:** When Excel saves a file as "CSV UTF-8", it adds an invisible mark (called a BOM) at the start of the file. Because of this, the first header becomes `\ufeffname` instead of `name`, and every row looks like it has no name. Opening the file with `utf-8-sig` removes this mark. If the CSV is saved in a different encoding, the script shows a message asking to save it as "CSV UTF-8".
- **Personal data:** Emails are personal data, so the script only prints a masked version (`a*****@example.com`). The sample CSV is made up and uses `example.com`, which is a domain reserved for examples, so there is no real person's data in this repository. The `.db` files are in `.gitignore`.

### 4. Most complex Python code I have written

Link: not available. This is company code in a private Cycops repository, so I cannot share it publicly. I can walk through it on a screen share.

It is the Python service of the sensitive data scanner I built at Cycops. It runs a DeBERTa-v3 classifier and a GLiNER model that I fine-tuned on 1,314 labeled examples. The scanner itself is written in Go, and the MiniLM model runs inside the Go agent using ONNX Runtime, not in Python. The Python code that you can run is in Problem Statement 1 above.

### 5. Most complex database code I have written

Link: not available. This is also company code in a private Cycops repository. I can show it on a screen share.

Nakul is a multi-tenant learning platform at Cycops (Next.js, TypeScript, PostgreSQL with Drizzle ORM, Redis), and it is now live for client organizations. The hardest part was keeping each client's data separate. The database has 60 tables, and 55 of them use PostgreSQL row-level security. This means every query only sees the rows of the organization that is logged in, so even if there is a bug in the app code, one client cannot see another client's data. I also load-tested the live quizzes with 500 users.

---

## Problem Statement 2

- [Q1: Rating myself on LLM, Deep Learning, AI, ML](part2_answers/q1_self_rating.md): I rated myself B in all four, with the reason for each.
- [Q2: Key components of an LLM chatbot](part2_answers/q2_llm_chatbot_architecture.md): the main parts, how RAG works, security, and how I would test it. I also added a small demo of the input and output checks that you can run (`python part2_answers/guardrail_demo.py`). It also shows one attack that gets past the checks.
- [Q3: Vector databases](part2_answers/q3_vector_databases.md): how they work, the main options, and why I would choose pgvector for a problem I defined myself.

![How an LLM chatbot answers a question](part2_answers/images/chatbot_architecture.png)

---

## Problem Statement 3

**Sensitive data scanner at Cycops.** Link: not available, because it is in a private company repository.

It is a scanner that finds Aadhaar numbers, PAN numbers, card numbers, and leaked credentials in files on client computers. It has checked more than 540,000 files.

Why it is hard:

1. Most matches are not real. A 12-digit number can be an Aadhaar number or just an invoice number. So pattern matching alone gives a lot of false alarms, and people stop trusting the alerts.
2. It runs on the client's own laptops, so it has to be light and fast. That is why a small MiniLM model runs inside the Go agent on the laptop (using ONNX Runtime), and the bigger DeBERTa-v3 and GLiNER models run in a separate Python service on the server.
3. Missing a real Aadhaar or card number can lead to a data leak, but every false alarm reduces trust. So DeBERTa-v3 gives each match a score. A score of 0.72 or more is kept, a score under 0.35 is dropped, and anything in between is sent to GLiNER for a second check. GLiNER is the model I fine-tuned on 1,314 labeled examples.

---

## Assumptions

- Task 1: I took the Open Library search API as "the external REST API with books". The default search is "cyber security", with 10 results.
- Task 2: There is no public API for scores, so I created my own data and serve it locally. All scores are out of 100.
- Task 3: The CSV file has a header row with `name` and `email` columns.
- The sample data in Tasks 2 and 3 is made up.
- The databases are created when the scripts run, and they are not added to git.
- All SQL queries use `?` placeholders and never f-strings, so user data cannot change the SQL query (no SQL injection).
