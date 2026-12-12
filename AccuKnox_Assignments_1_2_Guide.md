# AccuKnox – AI Security Engineer Trainee
## Step-by-step guide for Assignments 1, 2 & 3 (beginner-friendly)

> **How to use this guide:** It tells you *what* to build, *in what order*, and *what a reviewer will look for*. It does **not** give finished code or finished answers, on purpose. The email says copied or ChatGPT-generated answers mean rejection, and the interview will test everything you submit. Write every line yourself. Short syntax reminders are included where they save you a docs lookup.
>
> **Golden rule for all code: keep it simple.** Small functions, clear names, plain `print()` messages, comments only where the "why" isn't obvious. If you can't explain a line out loud, simplify it.
>
> **Your environment:** Windows 11, PowerShell, Python 3.10+, VS Code.
> Your project folder already exists and is already a git repo: `C:\Users\Abhayraj B\-Accuknox_Assignment`
>
> **Only Assignment 1 needs the Python setup.** Assignments 2 and 3 are written answers (document + diagram tool). All code and setup live inside the `AssignmentNo1` folder.

---

## Contents
0. One-time setup
1. Assignment 1: Python + SQLite (Tasks 1–3, Q4, Q5, README)
2. Assignment 2: LLM / AI written answers (Q1–Q3)
3. Assignment 3: Project you're proud of
4. Final packaging (PDF) + checklists + time plan

---

## 0. One-time setup (≈15 min)

Open a PowerShell terminal in VS Code (**Terminal → New Terminal**). It opens in your project folder. Move into the Assignment 1 folder first; **every command in Assignment 1 is run from here**:

```powershell
cd AssignmentNo1
python --version                      # must show 3.10 or higher
python -m venv .venv                  # create a virtual environment
.venv\Scripts\Activate.ps1            # activate it; you'll see (.venv) at the start of the line
pip install requests matplotlib       # the only two libraries you need
pip freeze > requirements.txt
```

If activation fails with "running scripts is disabled on this system", run this once, then try again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

> Every time you open a new terminal: `cd AssignmentNo1`, then activate the venv again with `.venv\Scripts\Activate.ps1`.

Create this folder structure **before** writing any code:

```
-Accuknox_Assignment/
├── .gitignore                    # at the top, so it covers every folder
├── AccuKnox_Assignments_1_2_Guide.md
├── AssignmentNo1/                # all code + setup lives here
│   ├── .venv/
│   ├── README.md                 # how to run + ALL assumptions
│   ├── requirements.txt
│   ├── task1_books/
│   │   └── books_api_to_sqlite.py
│   ├── task2_scores/
│   │   ├── students.json         # your own dataset (see Task 2)
│   │   └── scores_chart.py
│   ├── task3_csv/
│   │   ├── users.csv             # your own dataset (see Task 3)
│   │   └── csv_to_sqlite.py
│   └── output/                   # generated .db files + chart PNG
└── AssignmentNo2/                # optional: notes + diagram images for the PDF
```

> 📌 All file paths in the scripts (like `output/books.db`) are relative to `AssignmentNo1`, so always run the scripts from inside that folder.

Put these lines in the top-level `.gitignore`:
```
.venv/
__pycache__/
*.db
.env
```
(Keep the chart PNG out of `.gitignore` if you want reviewers to see it in the repo.)

### Rules for all three scripts (reviewers check these)

Keep these. They're simple and they show good habits:

| Rule | Why it matters | How |
|---|---|---|
| Small functions + a main entry point | Easy to read and explain | `def fetch_…()`, `def save_…()`, `def show_…()` and at the bottom `if __name__ == "__main__": main()` |
| **Parameterized SQL only** | Prevents SQL injection (mention this in your README; it's a **security** role) | Use `?` placeholders. **Never** put values into SQL with f-strings |
| Safe API calls | No hanging forever, clear errors | `requests.get(url, timeout=10)`, then `response.raise_for_status()`, inside `try/except requests.RequestException` |
| Clear messages | No silent failures | Plain `print()` is enough, e.g. `print("Saved 20 books")` |
| No duplicates on re-run | Running the script twice must not double the data | `UNIQUE` constraint + `INSERT OR IGNORE` (explained per task) |
| Commit your DB changes | Otherwise nothing is saved | `conn.commit()` after inserting, `conn.close()` at the end |

**Skip these (not needed for this assignment):** `argparse`, the `logging` module, type hints like `-> list[dict]`, classes, pandas, FastAPI. Simple and correct beats fancy.

---

## 1. ASSIGNMENT 1: Python + SQLite

### Task 1: Books from an API → SQLite → display

**Goal:** Fetch books (title, author, publication year) from a REST API, save them in SQLite, then read them back **from the database** and print them.

**Step 1: Look at the API first.**
The problem doesn't name an API, so you choose one and write it down as an assumption. Use **Open Library** (free, no key needed):

```
https://openlibrary.org/search.json?q=python&limit=20
```

Open it in your browser and look at the JSON before writing code. The books are in the `docs` list. Each book has:
- `title` (text)
- `author_name`, which is a **list**, e.g. `["Mark Lutz"]`, and is sometimes **missing**
- `first_publish_year`, a number, also sometimes **missing**

**Step 2: Design the table.**
```
books(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  author TEXT NOT NULL,
  publication_year INTEGER,
  UNIQUE(title, author)          -- stops duplicates when you run the script again
)
```

> ⚠️ **Watch out:** if the author is missing, store the text `"Unknown"`, **not** `None`. SQLite treats every `NULL` as different from every other `NULL`, so `UNIQUE(title, author)` won't block a duplicate book whose author is `NULL`. Using `"Unknown"` fixes this.

Decision to write down: if a book has several authors, join them with `", "` (simplest). Example: `", ".join(["A", "B"])` gives `"A, B"`.

**Step 3: Write these functions, one at a time, testing each with `print()`.**

1. `fetch_books(url)`: calls the API and returns the `docs` list.
2. `clean_book(item)`: turns one raw item into a simple tuple `(title, author, year)`.
   - No title → return `None` (skip it)
   - No author → `"Unknown"`
   - No year → `None` (that's fine for the year column)
3. `create_table(conn)`: `CREATE TABLE IF NOT EXISTS books (...)`
4. `save_books(conn, books)`: insert with `INSERT OR IGNORE`, then `conn.commit()`.
5. `show_books(conn)`: `SELECT title, author, publication_year FROM books ORDER BY publication_year`, then print a neat table. **Read from the DB, not from the API response.** That proves the saving worked.
6. `main()`: connects to `output/books.db`, calls the functions above in order, closes the connection.

Syntax reminders:
```python
conn = sqlite3.connect("output/books.db")
conn.execute("INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)", (title, author, year))
print(f"{title[:40]:<40} | {author[:25]:<25} | {year}")   # :<40 pads text to 40 characters
```

> 📌 The `output/` folder must exist before you connect, or SQLite gives an error. Create it once by hand, or in code with `os.makedirs("output", exist_ok=True)`.

**Step 4: Test.**
- Run it once and note the number of books. Run it **again**: the number must stay the same.
- Change the URL to something wrong (e.g. `https://openlibrary.org/wrong`) and check you get a clean message, not a long red error. Then change it back.

**Step 5: Screenshot** the terminal output for the PDF.

Run with:
```powershell
python task1_books\books_api_to_sqlite.py
```

---

### Task 2: Student scores from an API → average → bar chart

**Goal:** Fetch student test scores from an API, calculate the average, and draw a bar chart.

**Step 1: Where does the data come from? (key assumption)**
No public API gives student scores, so **you create the data and serve it over HTTP** yourself. Use two stages:

| Stage | How | When |
|---|---|---|
| **While building** | Run a tiny local server: open a **second** terminal, `cd task2_scores`, run `python -m http.server 8000`, and fetch `http://localhost:8000/students.json` | Works right away; no GitHub needed yet |
| **Final version** | After pushing to GitHub, fetch the **raw** URL: `https://raw.githubusercontent.com/abhayraj2705/<repo-name>/main/AssignmentNo1/task2_scores/students.json` | Works for the reviewer too, without running your server |

> ⚠️ The GitHub raw link only works **after** you push `students.json`. Build with the local server first, then switch the URL at the end. Write both in the README.

**Step 2: Create `students.json` yourself** (10–15 students, realistic names, a mix of scores):
```json
[
  {"id": 1, "name": "…", "score": 78},
  {"id": 2, "name": "…", "score": 91}
]
```
Include **one bad record on purpose**, e.g. a score of `105` or no `score` key at all. Your code should skip it and say so. That's a nice data-quality and security touch.

**Step 3: Write these functions.**
1. `fetch_scores(url)`: returns the list of records.
2. `keep_valid(records)`: keep only records where `score` exists, is a number, and is between 0 and 100. `print()` each one you skip and why.
   Hint: `record.get("score")` returns `None` instead of crashing when the key is missing.
3. `calculate_average(records)`: `sum(scores) / len(scores)`. If the list is empty, return `0` (avoid dividing by zero).
4. `draw_chart(records, average)` with matplotlib:
   - One bar per student (x = name, y = score)
   - A dashed **average line**: `plt.axhline(average, linestyle="--", color="red", label=f"Average: {average:.2f}")`
   - Title, x and y labels, `plt.legend()`, `plt.ylim(0, 100)`, `plt.xticks(rotation=45)` if names overlap
   - `plt.tight_layout()` then `plt.savefig("output/scores_chart.png")`
   - `plt.show()` is optional. Always save the file, because the reviewer needs the PNG.
5. Print the average, highest score, lowest score and number of students in the terminal.

**Step 4: Put the PNG in the PDF.** The reviewer will want to see the chart without running your code.

Run with:
```powershell
python task2_scores\scores_chart.py
```

---

### Task 3: CSV → SQLite

**Goal:** Read a CSV of users (name, email) and insert the rows into SQLite.

**Step 1: Create `users.csv` yourself** (15–20 rows). First line is the header: `name,email`. Include, on purpose:
- 1 **duplicate** email (same email on two rows)
- 1 **invalid** email (e.g. `rahul.gmail.com`, no `@`)
- 1 row with a **blank name**
- 1 email with **extra spaces and capitals** (e.g. `  Priya@Example.COM `), which should be cleaned, not rejected

This lets you *show* validation instead of just claiming it.

**Step 2: Design the table.**
```
users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE
)
```

**Step 3: Write these functions.**
1. `read_csv(path)`: use Python's built-in `csv.DictReader` (no pandas needed; say "fewer dependencies" in the README). Open the file with `open(path, newline="", encoding="utf-8")`. Each row becomes a dict like `{"name": "...", "email": "..."}`.
2. `clean_row(row)`: `.strip()` both values and `.lower()` the email.
3. `is_valid(name, email)`: name not blank, and email matches a simple pattern:
   ```python
   re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)
   ```
   In the README, say this is a basic check and not a full email validator.
4. `insert_users(conn, rows)`: insert **one row at a time** in a loop so you can count what happened:
   ```python
   cursor = conn.execute("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email))
   if cursor.rowcount == 1:   # 1 = inserted, 0 = ignored because the email already exists
       inserted += 1
   else:
       duplicates += 1
   ```
   Then `conn.commit()`.
5. Print a summary, then print the table contents. With the sample rows above, a first run looks like:
   ```
   Read 20 | Inserted 17 | Skipped 3 (1 invalid email, 1 blank name, 1 duplicate)
   ```

Keep the CSV path and DB path as simple variables at the top of the file, e.g. `CSV_PATH = "task3_csv/users.csv"`.

**Step 4: Test.** Run it twice. The second run must insert **0** rows (all of them count as duplicates).

Run with:
```powershell
python task3_csv\csv_to_sqlite.py
```

> 💡 To peek inside any `.db` file without writing code, install the free **SQLite Viewer** extension in VS Code and click the file.

---

### Q4: Link to "the most complex Python code you've written"

Be honest here. Recommended answer pattern:
- Link **this assignment repo** (once it's clean and documented). That is real Python you wrote.
- Add 1–2 lines: *"My production work is primarily in TypeScript/Node.js (MERN). For depth of code, see <link to your strongest TS repo>."*
- If DeepGuard or Virasat has Python you personally wrote (model inference, preprocessing), link that file or folder and state **your** part. Don't claim group work as only yours.

### Q5: Link to "the most complex database code you've written"

- Pick your strongest real database work: MongoDB schemas, aggregation pipelines, indexes, Supabase/Postgres tables with RLS policies, migrations.
- Link the **specific file or folder**, not just the repo root, and add 2 lines on what makes it non-trivial (e.g. "aggregation pipeline for a leaderboard with $lookup + $group", "row-level security policies so users only read their own rows"). RLS fits the security role well.
- If the code is private (client work or HackoSquad), say so and offer to walk through it in the interview, or make a public gist of a cleaned-up excerpt with **no secrets, keys or client data**.

### README.md contents (required; this is where assumptions go)

1. Project title + one-line description
2. Setup (Windows):
   ```powershell
   cd AssignmentNo1
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. How to run each task (the exact `python task…` commands above)
4. **Assumptions** (numbered list). Examples to adapt:
   1. Open Library chosen as the books API; "publication year" = `first_publish_year`
   2. Multiple authors joined into one text; missing author stored as `"Unknown"`
   3. Student-score data is a self-made JSON file, served locally while developing and from GitHub raw in the final version
   4. Scores that are missing or outside 0–100 are treated as invalid and skipped
   5. Email validation is a basic pattern check, not a full email standard check
   6. Emails are stored lowercase and trimmed; the same email can't be inserted twice
   7. Database files are created in `output/`; running a script again doesn't create duplicates
5. **Design decisions:** parameterized queries (SQL-injection safety), request timeouts, UNIQUE constraints, input validation
6. Sample output screenshots

### Before you push

- [ ] `.venv`, `__pycache__` and any `.env` are in `.gitignore`
- [ ] No API keys or personal data in the repo
- [ ] Task 2 uses the GitHub raw URL (not localhost) in the final version
- [ ] Each script runs from a **fresh clone**: clone the repo into a different folder (e.g. your Desktop), set up the venv, and run all three
- [ ] Repo is **public** and the links open in an incognito window
- [ ] Small commits with clear messages as you go (e.g. "Add Task 1 fetch and save"). One giant commit looks copy-pasted.

---

## 2. ASSIGNMENT 2: LLM / AI questions (written)

The email says they want to see your **research ability and high-level approach**, with figures and tables encouraged. Aim for **3–5 pages total** for Assignment 2. Write in your own words: read sources first, close them, then write.

### Q1: Self-rating (A / B / C)

Present it as a table, with **one line of evidence per row**. Evidence is what makes the rating believable.

| Area | Rating | Evidence (your real work) |
|---|---|---|
| LLM | ? | e.g. API integration with GPT-4/Gemini/Claude, LangChain, streaming over WebSockets in IDEA |
| Deep Learning | ? | e.g. what *you* did in DeepGuard: trained a model, or only used a pretrained one? |
| AI (general) | ? | … |
| ML | ? | … |

Guidance:
- **A = "can code independently."** Only put A where you could build it from scratch in an interview with no help.
- Application-level LLM work (calling APIs, RAG, prompt design, streaming) supports a **B, or a qualified A for LLM application development**. If you choose A, add the qualifier: *"A for building LLM applications; B/C for training or fine-tuning models."*
- If you haven't trained a neural network yourself, Deep Learning is **C**, or B if you did it with guidance in a group project.
- An honest C with a "currently learning X via Y" note reads better than an A you can't defend.

### Q2: Key architectural components of an LLM-based chatbot

**Structure your answer like this:**

1. **One-paragraph framing.** State the type of chatbot you're designing (e.g. "a customer-support chatbot that answers from internal documentation"). A concrete example makes every component easier to explain.

2. **An architecture diagram** (the most important element). Draw it in draw.io or Excalidraw (both free, in the browser) and export it as a PNG. Show two flows:
   - **Ingestion (done ahead of time):** Documents → Loader → Chunker → Embedding model → Vector DB
   - **Query (live, per question):** User → UI → Backend → (input guardrails) → Retriever (vector DB) → [optional re-ranker] → Prompt builder (system prompt + retrieved context + chat history) → LLM → (output guardrails) → Response (streamed) → User
   - Side components: conversation memory store, tools/function calling, logging and evaluation

3. **Component table.** One row per component: *what it does / options / key design decision*. Research and cover:

| # | Component | What to research and explain |
|---|---|---|
| 1 | Frontend / UI | Chat interface, streaming tokens (SSE vs WebSockets; you have real experience with this) |
| 2 | Backend / Orchestrator | The glue: auth, rate limiting, routing; frameworks (LangChain, LlamaIndex, or plain code) |
| 3 | LLM | Hosted API vs self-hosted open model; trade-offs (cost, speed, data privacy, quality) |
| 4 | Prompt management | System prompt, templates, versioning |
| 5 | Conversation memory | Recent messages vs summaries vs long-term memory; the context-window limit |
| 6 | RAG pipeline | Chunking (size/overlap), embedding model, retrieval (top-k, similarity), re-ranking, hybrid search (keyword + vector) |
| 7 | Vector database | Link to Q3 |
| 8 | Tools / function calling | When the bot needs live data or actions (APIs, database lookups) |
| 9 | **Guardrails & security** | **Your differentiator. Spend extra effort here** (see below) |
| 10 | Monitoring & evaluation | Logging prompts and responses, tracing, metrics (speed, cost, answer accuracy, hallucination rate), user feedback |
| 11 | Caching & cost control | Caching repeated questions, token limits, using a cheaper model for easy questions |

4. **Security section (give it its own sub-heading).** Research the **OWASP Top 10 for LLM Applications** and cover at least:
   - **Prompt injection**: direct (user types "ignore previous instructions") and **indirect** (malicious text hidden inside a retrieved document or web page)
   - **Sensitive information disclosure**: the bot leaking its system prompt, personal data, or documents the user shouldn't see
   - **Access control in RAG**: retrieval must respect user permissions (filter chunks by team or role *before* the LLM sees them)
   - **Excessive agency**: tools with too many permissions; give the least access needed, and require human approval for risky actions
   - **Output handling**: never run or display LLM output without checking it (risk of XSS, or SQL built from LLM output)
   - Mitigations: input/output filters, hiding personal data, an allow-list of tools, rate limiting, audit logs, red-teaming

   Connect this to your background in 1–2 lines (NPTEL Ethical Hacking, HackoSquad CTF platform).

5. **Closing paragraph.** Name 2–3 trade-offs you'd decide based on requirements, e.g. accuracy vs speed, hosted vs self-hosted for data privacy.

### Q3: Vector databases + choose one for a problem you define

**Part A: Explain vector databases** (about 1 page). Cover, in your own words:
1. **Embeddings**: text or images turned into lists of numbers (vectors) where similar meanings end up close together. Include a simple figure, e.g. a 2D scatter plot where similar sentences cluster.
2. **Similarity measures**: cosine similarity, dot product, Euclidean distance (one line each).
3. **Why a normal database isn't enough**: comparing a query against millions of vectors one by one is too slow, so vector DBs use **ANN (Approximate Nearest Neighbour)** indexes.
4. **Index types**: HNSW (graph-based, fast, uses more memory), IVF (clustering-based), PQ (compression). Explain the speed vs accuracy vs memory trade-off.
5. **Features beyond search**: metadata filtering, hybrid (keyword + vector) search, updates and deletes, multi-tenancy, persistence, scaling.
6. **Vector library vs vector database**: FAISS is a *library*; Pinecone, Qdrant and others are *databases*. People often mix these up, so explaining the difference helps.

**Part B: Define a hypothetical problem.** Pick one tied to the security role, for example:
> *"A security-operations assistant for a mid-size company: analysts ask questions in plain English over ~500K chunks of internal runbooks, past incident reports and threat-intel notes. Requirements: self-hosted (data can't leave the company), filter by team/classification level, hybrid search (exact CVE IDs + meaning), retrieval under 200 ms."*

Writing clear requirements (scale, speed, hosting, filtering, budget, team skills) is what makes your choice defensible.

**Part C: Comparison table + decision.** Research these candidates and fill in the table yourself from their official docs (features change, so check current docs instead of relying on memory):

| Criterion | Pinecone | Qdrant | Weaviate | Milvus | Chroma | pgvector (Postgres) |
|---|---|---|---|---|---|---|
| Hosting (managed / self-host / both) | | | | | | |
| Open source? | | | | | | |
| Metadata filtering | | | | | | |
| Hybrid search | | | | | | |
| Scale it suits | | | | | | |
| How hard to run | | | | | | |
| Best fit for | | | | | | |

Then write a **"Decision" paragraph**: name your pick, give 3–4 reasons tied *directly* to your stated requirements, name **one or two options you rejected and why**, and state the risks or limits of your choice. End with "when I would choose differently" (e.g. "if the team already runs Postgres and has under 1M vectors, pgvector avoids adding a new system"). That shows mature judgement.

### Research sources to use (cite them at the end of Assignment 2)
- OWASP Top 10 for LLM Applications (official OWASP GenAI project site)
- Official docs of each vector DB you compare
- LangChain / LlamaIndex docs: RAG concepts
- The original HNSW paper (Malkov & Yashunin), if you want depth on indexing
- Pinecone's learning center articles on embeddings and vector search (good beginner explainers)

Keep a reference list (title + URL). Citing sources is part of "research ability."

---

## 3. ASSIGNMENT 3: A project you're proud of

The PDF asks for two things only:
- **One link** to a project you built
- **3 lines on why it was hard**

**Step 1: Pick the project.** Choose the one where *you* solved the hardest technical problem and can talk about it for 10 minutes. A project with a security or AI angle fits this role best. Make sure the link is public and opens in an incognito window (or link to a live demo + repo).

**Step 2: Write the 3 lines.** One line each:
1. **The hard problem:** what made it technically difficult (not "it was big", but *what* was hard, e.g. "keeping real-time state in sync for 100+ users over WebSockets").
2. **What you did:** the specific approach or design decision you made to solve it.
3. **The result / what you learned:** a number if you have one (speed, users, accuracy), or the key lesson.

Tips:
- Be specific and use real numbers. "Hard because of X; I solved it with Y; result Z" is the strongest pattern.
- If it was a team project, say what **your** part was.
- Expect the interviewer to dig into this one, so pick something you know inside out.

---

## 4. FINAL PACKAGING (PDF)

**File name:** `Abhayraj_B_AccuKnox_Assignment.pdf` (they asked for it to be saved under your name)

**Suggested document outline:**
1. Cover: name, email, phone, role applied for, date, GitHub repo link
2. Assignment 1
   - Repo link + how to run (short)
   - Task 1: approach (3–4 lines), assumptions, table design, output screenshot
   - Task 2: approach, dataset assumption, **chart image**, average value
   - Task 3: approach, validation rules, output summary screenshot
   - Q4 and Q5 links, each with 2 lines of context
3. Assignment 2
   - Q1 rating table
   - Q2 architecture diagram + component table + security section
   - Q3 explanation + problem + comparison table + decision
   - References
4. Assignment 3: project link + 3 lines

Easy way to build the PDF: write it in Google Docs or Word, paste in screenshots and diagrams, then **File → Download → PDF**.

**Attach separately:** your latest resume PDF.

### Final checklist before sending
- [ ] All 3 assignments are in the PDF
- [ ] Every link opens in an incognito window
- [ ] Code runs from a fresh clone
- [ ] All assumptions listed in both the README and the PDF
- [ ] Self-ratings are ones you can defend live
- [ ] Every component in your Q2 diagram is something you can explain for 2 minutes
- [ ] You can justify your vector DB pick out loud and name what you rejected
- [ ] Spell-check + consistent headings and fonts
- [ ] Resume attached
- [ ] Reply on the same email thread (keeps context for the recruiter)

### Suggested time plan
| Block | Work | Time |
|---|---|---|
| 1 | Setup + Task 1 | 1.5 h |
| 2 | Task 2 (data + chart) | 1 h |
| 3 | Task 3 + README + push | 1.5 h |
| 4 | Research for Q2/Q3 (read, take notes) | 2 h |
| 5 | Write Q1–Q3 + diagram | 2.5 h |
| 6 | Assignment 3 + compile PDF + checklist | 1 h |
| | **Total** | **≈ 9–10 h** |

> When each piece is drafted, send it back for review: code review, a fact check of Q2/Q3, or a mock interview on your own answers.
