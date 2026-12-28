# CampusFind

CampusFind is a campus lost and found web application built with Python, Flask, SQLite, HTML, CSS, and JavaScript using data structures and algorithms.

- **GitHub Repository:** https://github.com/girishbr757-cloud/campusfind
- **Live URL:** https://campusfind-jbke.onrender.com

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export REVIEWER_PASSWORD=choose-a-password
export FLASK_SECRET_KEY=choose-a-long-random-string
python app.py
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
$env:REVIEWER_PASSWORD="choose-a-password"
$env:FLASK_SECRET_KEY="choose-a-long-random-string"
python app.py
```

If the SQLite database is empty, startup automatically seeds **60** synthetic campus lost/found records (including duplicate names, match pairs, and no-match cases) and **4** pending claims.

Run automated tests and benchmarks:

```bash
python tests.py
python benchmark.py
```

## Features

- **F1 (Linked List CRUD):** Add, view, edit, and delete lost/found records stored in `ItemLinkedList` (`id`, `name`, `category`, `description`, `location`, `date`, `type`, `status`). Editing and deleting require reviewer sign-in on `/claims`.
- **F2 (Linear Search & Hash Lookup):** Substring linear search by name or category with comparison counting, plus separate-chaining `HashTable` lookups by `id` or normalized `name` (supporting duplicates and missing-key handling).
- **F3 (Bubble Sort & Insertion Sort):** Sorts active records by `name` or `date` (ascending or descending) using both algorithms on the same input and compares comparisons, swaps/shifts, and runtime.
- **F4 (Category Index & Match Suggestions):** Indexes open `found` items by category in a hash table and ranks matches by name overlap, location similarity, and date proximity with reasons. Includes notice: *a suggestion is not proof of ownership.*
- **F5 (FIFO Claims Queue & Private Reviewer Panel):** Public claim submissions enqueue into `ClaimQueue` (FIFO). Authenticated reviewers (`REVIEWER_PASSWORD` env var) dequeue the front claim to approve (marking the item `returned` and updating indexes) or reject.
- **F6 (Undo Delete Stack):** Deleted items are pushed onto `UndoStack` (LIFO); reviewer Undo pops the latest deleted item, restores it to the linked list and SQLite, and rebuilds hash indexes.
- **F7 (Performance Benchmarks):** Live empirical vs. theoretical complexity table and chart across `N = 50, 100, 500` at `/performance`.

## DSA Logic

| Feature | Structure / Algorithm | Complexity |
| --- | --- | --- |
| Record list (F1) | Singly linked list (`head`, `tail`, `size`) | Append `O(1)`, Update/Delete `O(n)` |
| Direct lookup (F2) | Separate-chaining hash table (polynomial hash) | Lookup `O(1)` avg, `O(n)` worst |
| Search (F2) | Linear scan | `O(n)` time, `O(1)` aux space |
| Sorting (F3) | Bubble sort & Insertion sort | `O(n)` best, `O(n²)` worst, `O(1)` aux space |
| Match index (F4) | Category hash table + insertion-sorted scorer | `O(1 + k²)` avg |
| Claims (F5) | Linked-list FIFO queue | `O(1)` enqueue/dequeue |
| Undo (F6) | Linked-list LIFO stack | `O(1)` push/pop |

## Deploy on Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app --workers 1`
- **Environment Variables:** `REVIEWER_PASSWORD`, `FLASK_SECRET_KEY`

Use `--workers 1` so all requests share the same in-memory DSA structures, and rely on automatic seeding when Render's free-tier ephemeral storage resets on restart.
