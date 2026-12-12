# AccuKnox Assignment 1: Python + SQLite

Three small Python scripts: fetch data from APIs and a CSV file, store it in SQLite, and display or visualize it.

| Task | Script | What it does |
|---|---|---|
| 1 | `task1_books/books_api_to_sqlite.py` | Fetches books from the Open Library API → stores them in SQLite → prints them from the DB |
| 2 | `task2_scores/scores_chart.py` | Fetches student scores over HTTP → validates → average → bar chart PNG |
| 3 | `task3_csv/csv_to_sqlite.py` | Reads users from a CSV → cleans and validates → inserts into SQLite |

## Setup (Windows PowerShell)

```powershell
cd AssignmentNo1
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Libraries used: `requests` (HTTP calls) and `matplotlib` (chart). `sqlite3`, `csv` and `re` come with Python.

## How to run

Run every command from inside the `AssignmentNo1` folder.

**Task 1**
```powershell
python task1_books\books_api_to_sqlite.py
```

**Task 2:** first serve the data in a second terminal, then run the script:
```powershell
# terminal 2
cd task2_scores
python -m http.server 8000

# terminal 1
python task2_scores\scores_chart.py
```
The chart is saved to `output/scores_chart.png`.

**Task 3**
```powershell
python task3_csv\csv_to_sqlite.py
```

Database files (`books.db`, `users.db`) are created in `output/`. Sample terminal output of each task is saved in `output/task1_output.txt`, `task2_output.txt` and `task3_output.txt`.

## Assumptions

1. **Books API:** Open Library Search API (`https://openlibrary.org/search.json?q=python&limit=20`), free with no API key. "Publication year" = `first_publish_year`.
2. A book with several authors is stored with the authors joined in one text field (`"A, B"`). A book with no author is stored as `"Unknown"`, and one with no year is stored with an empty year (`NULL`).
3. **Student scores:** no public API provides student scores, so I created `students.json` myself and serve it over HTTP. It is served locally with `python -m http.server` while developing; after pushing to GitHub, `SCORES_URL` can point to the file's GitHub "raw" link.
4. A score is valid only if it is a number from 0 to 100. Missing or out-of-range scores are skipped and reported. The dataset has one of each on purpose (Rahul = 105, Nisha = no score).
5. **CSV users:** `users.csv` is a sample file I created. It contains, on purpose, 1 invalid email, 1 blank name, 1 duplicate email, and 1 email with extra spaces and capital letters.
6. Names and emails are trimmed and emails are stored in lowercase, so `  Priya@Example.COM ` becomes `priya@example.com`.
7. Email validation is a basic pattern check (`something@something.something`), not a full email-standard validator.
8. The first row with a given email wins. Later rows with the same email are skipped as duplicates.

## Design decisions

- **SQL-injection safety:** every query uses `?` placeholders. No user or API data is ever put into SQL with string formatting.
- **No duplicates on re-run:** `UNIQUE` constraints (`title + author` for books, `email` for users) together with `INSERT OR IGNORE`. Running a script twice adds no new rows. Rows are inserted one at a time so the scripts can count new rows vs skipped rows using `cursor.rowcount`.
- **Safe network calls:** `timeout=10` so a request never hangs, `raise_for_status()` to catch 4xx/5xx errors, and `try/except requests.RequestException` to print a clear message instead of crashing.
- **Input validation:** API data and CSV data are checked before they reach the database (missing fields, ranges, email format).
- **Data shown from the database:** Task 1 and Task 3 print the rows by reading them back from SQLite, which proves the data was stored.
- **Simple structure:** each script has small functions (fetch → clean/validate → save → show) and a `main()` entry point.
- **Few dependencies:** the built-in `csv` module is used instead of pandas.

## Sample output

**Task 2 chart:** green bars are at or above the average, orange bars are below it.

![Scores chart](output/scores_chart.png)

**Task 3 summary**
```
Read 20 | Inserted 17 | Skipped 3 (1 invalid email, 1 blank name, 1 duplicate)
```
