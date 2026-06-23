# 📚 Library Management System

> A lightweight, file-backed command-line application for managing the
> catalogue, members and borrowing records of a small university library.

**Module:** B100 — Introduction to Computer Programming with Python
**Institution:** Gisma University of Applied Sciences, School of Computer Science
**Language:** Python 3.8+
**Dependencies:** None (standard library only)

---

## 📑 Table of Contents

1. [Overview](#-overview)
2. [Key Features](#-key-features)
3. [Repository Layout](#-repository-layout)
4. [Installation](#-installation)
5. [How to Run](#-how-to-run)
6. [Example Usage](#-example-usage)
7. [Data Source](#-data-source)
8. [Design Notes](#-design-notes)
9. [Testing](#-testing)
10. [Assessment Compliance Checklist](#-assessment-compliance-checklist)
11. [References](#-references)

---

## 🎯 Overview

Many small departmental or campus branch libraries still rely on
spreadsheet-based or paper-based records. These manual processes are
slow, error-prone, and make it difficult to track overdue loans or
generate usage reports.

The **Library Management System** is a small Python application that
consolidates catalogue management, membership management and loan
lifecycle management into a single menu-driven command-line tool. It is
designed to be run by a single librarian on the front desk, with **no
external dependencies** and **no database setup** required.

The system manages three core entities:

| Entity | Description |
| :--- | :--- |
| **Books** | The catalogue of titles held by the library, with copy counts. |
| **Members** | Registered library users who can borrow books. |
| **Borrowing Records** | Individual borrow/return transactions linking books and members. |

---

## ⭐ Key Features

### Catalogue Management
- Browse the full catalogue in a clean tabular view
- Search books by title, author, or genre (case-insensitive substring match)
- Add new books with auto-generated IDs (`B001`, `B002`, …)
- Remove books (with safety check — refused if copies are on loan)

### Member Management
- Register new members with auto-generated IDs (`U001`, `U002`, …)
- List all registered members with their current loans
- Remove members (with safety check — refused if books are outstanding)

### Loan Lifecycle
- **Issue** a book to a member (decrements available copies, creates a record)
- **Return** a book (increments available copies, marks record as returned)
- **Renew** an open loan (extends the due date by a configurable number of days)
- Automatic enforcement: cannot issue an unavailable book, cannot return a book not on loan

### Reporting
- **Overdue loans view** — lists all open loans past their due date with computed fines
- **One-page library report** — catalogue size, membership, active loans, overdue count, outstanding fines

### Reliability
- **File-based persistence** — three CSV files in `data/`; missing files are treated as empty datasets, so a fresh checkout still runs cleanly
- **Defensive error handling** — every file operation wrapped in `try/except`; the main menu has a top-level safety net so a single bad action never crashes the session
- **PEP 8 compliant** — verified with `pycodestyle`, every class and method has a docstring

---

## 📂 Repository Layout

```
library_system/
│
├── data/                         # Sample data files (CSV format)
│   ├── books.csv                 #   Book catalogue (12 real titles)
│   ├── users.csv                 #   Registered members (5 sample members)
│   └── records.csv               #   Borrowing transactions (5 sample records)
│
├── models.py                     # Entity classes: Book, User, BorrowingRecord
├── library.py                    # Library controller class (orchestration)
├── file_handler.py               # CSV I/O helpers (centralised persistence)
├── utils.py                      # Input validation, date helpers, ID generation
├── main.py                       # Menu-driven CLI (entry point)
│
├── report/                       # LaTeX source + compiled PDF for submission
│   ├── main.tex
│   └── main.pdf
│
├── README.md                     # This file
└── .gitignore
```

### Module responsibilities

| Module | Lines | Role |
| :--- | :---: | :--- |
| `models.py` | ~280 | Defines the three entity classes and their per-instance methods. Pure data + business rules; no I/O. |
| `library.py` | ~310 | The `Library` controller class. Owns collections of books/users/records and exposes all operations. |
| `file_handler.py` | ~100 | All CSV read/write/append operations in one place, with consistent exception handling. |
| `utils.py` | ~210 | Reusable helpers: input validation, date parsing, ID generation, table printing. |
| `main.py` | ~230 | The user-facing menu. The only file the user runs. |

### Class summary

| Class | Methods | Responsibility |
| :--- | :--- | :--- |
| `Book` | 5 public | Tracks copies owned vs. available; handles borrow/return copy accounting. |
| `User` | 5 public | Tracks member details and the list of book IDs currently on loan. |
| `BorrowingRecord` | 5 public | Tracks one borrow transaction; computes overdue fines; supports renewal. |
| `Library` | 14 public | Orchestrates entities; manages persistence; generates reports. |

---

## 🔧 Installation

The project has **no external dependencies** — it uses only the Python
standard library. You need Python 3.8 or newer.

### Step 1 — Clone the repository

```bash
git clone https://github.com/<your-username>/library_system.git
cd library_system
```

### Step 2 — (Optional) Create a virtual environment

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### Step 3 — (Optional) Verify PEP 8 compliance

```bash
pip install pycodestyle
pycodestyle --max-line-length 79 *.py
# Expected output: no errors
```

---

## ▶️ How to Run

From the project root, execute:

```bash
python main.py
```

You will see a welcome message showing how many books, members and
records were loaded, followed by the main menu. Use the numbers in
the menu to navigate.

The program saves all changes back to the CSV files in `data/` when
you choose option **0 (Save & exit)**. If you exit any other way
(e.g. close the terminal), changes since the last save will be lost.

---

## 📝 Example Usage

### Main menu

```text
Welcome to GISMA Central Library
Loaded 12 book(s), 5 member(s), 5 record(s).

------------------------------------------------------------
  LIBRARY MANAGEMENT SYSTEM -- MAIN MENU
------------------------------------------------------------
  1.  Browse catalogue
  2.  Search books
  3.  Add a new book
  4.  Register a new member
  5.  List members
  6.  Issue a book (borrow)
  7.  Return a book
  8.  Renew a loan
  9.  View overdue loans
 10.  Library report
  0.  Save & exit
------------------------------------------------------------
Choose an option:
```

### Issuing a book (successful path)

```text
Choose an option: 6

============================================================
  ISSUE A BOOK
============================================================
Book ID: B011
Member ID: U002
  + Loan created: [R006] book B011 -> user U002 | borrowed 2025-06-22 |
                  due 2025-07-06 | status: open
```

### Error handling — unknown book ID

```text
Choose an option: 6
Book ID: B999
Member ID: U001
  ! Book 'B999' does not exist
```

### Error handling — invalid numeric input

```text
Number of copies: abc
  -> Please enter a whole number.
Number of copies: 3
```

### Viewing overdue loans

```text
============================================================
  OVERDUE LOANS
============================================================
record_id | book_id | user_id | due_date   | fine
--------------------------------------------------
R001      | B001    | U001    | 2025-05-24 | 14.50
R002      | B002    | U001    | 2025-05-29 | 12.00
R003      | B005    | U003    | 2025-05-04 | 24.50
```

### Library report

```text
============================================================
  LIBRARY REPORT
============================================================
=== Report for GISMA Central Library ===
Catalogue entries : 12
Total copies      : 24
Available copies  : 21
Registered members: 5
Active loans      : 3
Overdue loans     : 3
Outstanding fines : 51.00
```

---

## 🌐 Data Source

The book catalogue shipped with the project (`data/books.csv`) is built
from **real, publicly verifiable book records** drawn from
**Open Library**, an open, editable library catalogue hosted by the
Internet Archive (Internet Archive, 2025).

### What was sourced from Open Library

Each book's **title**, **author** and **ISBN-13** were verified against
the Open Library Books API before being added to the catalogue. The
catalogue contains twelve titles spanning two domains relevant to a
university library:

- **Eight works of classic English literature** (Austen, Shelley,
  Melville, Conan Doyle, Carroll, Stoker, Wilde, Dickens) drawn from
  widely available Penguin Classics and Dover Thrift editions.
- **Four foundational software-engineering texts** (Hunt & Thomas,
  Martin, Matthes, Gamma et al.) widely used in undergraduate
  computer-science programmes.

### What was synthesised

The member records (`data/users.csv`) and borrowing records
(`data/records.csv`) are **synthetic**, created specifically to
demonstrate the borrowing lifecycle (active loans, overdue loans, and
already-returned loans with different due and return dates). **No real
personally identifiable information is included.**

| File | Source | Notes |
| :--- | :--- | :--- |
| `data/books.csv` | Open Library | Real titles, authors and ISBN-13 codes verified via the Books API. |
| `data/users.csv` | Synthetic | Fictional member names and contact details. |
| `data/records.csv` | Synthetic | Fictional borrow / return transactions for demonstration. |

### How the book data was verified

The Open Library Books API was queried for each candidate ISBN using a
URL of the form:

```
https://openlibrary.org/api/books?bibkeys=ISBN:<isbn>&format=json&jscmd=data
```

Only ISBNs for which the API returned a matching title and author were
kept. For example, the catalogue entry

```
B001,Pride and Prejudice,Jane Austen,9780141439518,Classic Fiction,2,1
```

corresponds to the Open Library record at
`https://openlibrary.org/isbn/9780141439518`, which lists the same
title and author.

### Included books

| ID | Title | Author | ISBN-13 |
| :--- | :--- | :--- | :--- |
| B001 | Pride and Prejudice | Jane Austen | 9780141439518 |
| B002 | Frankenstein | Mary Shelley | 9780486282114 |
| B003 | Moby-Dick | Herman Melville | 9780142437247 |
| B004 | Sherlock Holmes: The Complete Novels and Stories | Arthur Conan Doyle | 9780553212419 |
| B005 | Alice's Adventures in Wonderland | Lewis Carroll | 9780141439761 |
| B006 | Dracula | Bram Stoker | 9780141439846 |
| B007 | The Picture of Dorian Gray | Oscar Wilde | 9780141439570 |
| B008 | A Tale of Two Cities | Charles Dickens | 9780141439600 |
| B009 | The Pragmatic Programmer | Andy Hunt & David Thomas | 9780135957059 |
| B010 | Clean Code | Robert C. Martin | 9780132350884 |
| B011 | Python Crash Course | Eric Matthes | 9781593279288 |
| B012 | Design Patterns | Erich Gamma et al. | 9780201633610 |

---

## 🏗 Design Notes

### Layered architecture (MVC-inspired)

The system follows a simplified Model–View–Controller pattern
described by Gamma et al. (1994):

```
┌─────────────────────────────────────────────────────────┐
│  View (main.py)                                          │
│  Menu-driven CLI. Only handles input/output.             │
└──────────────────────────┬──────────────────────────────┘
                           │ calls
┌──────────────────────────▼──────────────────────────────┐
│  Controller (library.py)                                 │
│  Library class. Orchestrates entities, manages state.    │
└──────────────────────────┬──────────────────────────────┘
                           │ uses
┌──────────────────────────▼──────────────────────────────┐
│  Models (models.py) + Persistence (file_handler.py)      │
│  Book, User, BorrowingRecord entities + CSV I/O.         │
└─────────────────────────────────────────────────────────┘
```

### Design principles applied

| Principle | How it was applied |
| :--- | :--- |
| **Single Responsibility** | Each module has one job; each class has one job; each method does one thing. |
| **Separation of concerns** | Entity classes do not perform I/O. The controller does not print to the console. The menu does not contain business logic. |
| **Defensive programming** | Every external operation (file I/O, user input, entity lookup) is wrapped in validation or exception handling. |
| **Don't repeat yourself (DRY)** | Shared helpers (date parsing, ID generation, table printing) live in `utils.py`, not duplicated across modules. |
| **PEP 8 compliance** | 79-char line limit, snake_case for functions/variables, CamelCase for classes, docstrings everywhere. Verified with `pycodestyle`. |

### Why CSV was chosen

CSV was chosen over alternatives such as JSON or SQLite for three
reasons:

1. **Human-readable** — easy to inspect and debug by hand
2. **Universally editable** — can be opened in any spreadsheet application (a familiar workflow for library staff)
3. **No external dependencies** — the Python standard library ships with a `csv` module

---

## 🧪 Testing

The program was tested using a combination of automated smoke tests
and manual menu-driven testing.

### Automated smoke test

A self-contained smoke test exercises every key code path without
user interaction. It:

1. Creates a temporary data directory
2. Instantiates a fresh `Library`
3. Walks through the full workflow: add book → register member → issue loan → return loan → renew loan → search → save → reload
4. Verifies all four mandatory classes exist and each exposes ≥ 4 public methods
5. Confirms `ValueError` is raised for invalid input (e.g. negative copy count)
6. Verifies that data persists correctly across save/reload cycles

### Manual test scenarios

| # | Scenario | Expected behaviour |
| :--- | :--- | :--- |
| 1 | Fresh checkout with no `data/` directory | Starts with empty catalogue; does not crash |
| 2 | Browse catalogue | All 12 books displayed in tabular form |
| 3 | Search with matches and no matches | Matching books shown; "No books matched" message otherwise |
| 4 | Issue a book | Available copies decremented; record created; user's list updated |
| 5 | Return a book | Available copies incremented; record marked returned |
| 6 | Issue a non-existent book | Friendly error message, no crash |
| 7 | Return a book not on loan | Friendly error message, no crash |
| 8 | Remove a book with copies on loan | Refused with explanation |
| 9 | Renew an open loan | Due date moves forward by the requested number of days |
| 10 | View overdue loans | All open loans past due date shown with correct fines |
| 11 | Save & exit, then re-launch | All changes persisted correctly |
| 12 | Type `abc` where a number is expected | Prompt retries with helpful message |

---

## ✅ Assessment Compliance Checklist

This project satisfies all seven mandatory technical requirements
from the B100 assessment brief:

| # | Requirement | Status | Where it is demonstrated |
| :--- | :--- | :---: | :--- |
| 1 | At least four classes with meaningful attributes and methods | ✅ | `Book`, `User`, `BorrowingRecord`, `Library` in `models.py` + `library.py` |
| 2 | At least four methods per class | ✅ | Each class has ≥ 4 public methods (Library has 14) |
| 3 | Use of loops and conditional statements | ✅ | Main menu loop in `main.py`; conditionals in every entity method |
| 4 | File input/output operations | ✅ | `file_handler.py` reads/writes three CSV files |
| 5 | At least one example of proper exception handling | ✅ | `try/except` in `file_handler.py`; `ValueError` in models & controller; top-level safety net in `main.py` |
| 6 | Modules and packages (multiple Python files) | ✅ | Five modules: `models.py`, `library.py`, `file_handler.py`, `utils.py`, `main.py` |
| 7 | PEP 8 compliance + comments + docstrings | ✅ | `pycodestyle --max-line-length 79 *.py` reports no violations; every class and method has a docstring |

### Deliverables checklist

| # | Deliverable | Status |
| :--- | :--- | :---: |
| 1 | Python program with core functionalities | ✅ |
| 2 | GitHub repository with documentation | ✅ (this README) |
| 3 | Written report (LaTeX PDF) | ✅ (`report/main.pdf`) |
| — | Python source files (`.py`) | ✅ |
| — | Sample data files | ✅ (`data/*.csv`) |
| — | `README.md` with title, install/run, example, features, file list | ✅ (this file) |

---

## 📚 References

- Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994) *Design
  Patterns: Elements of Reusable Object-Oriented Software*. Reading,
  MA: Addison-Wesley.
- Internet Archive (2025) *Open Library Books API*. Available at:
  <https://openlibrary.org/developers/api> (Accessed: 22 June 2025).
- Lutz, M. (2013) *Learning Python*. 5th edn. Sebastopol, CA:
  O'Reilly Media.
- Martin, R. C. (2008) *Clean Code: A Handbook of Agile Software
  Craftsmanship*. Upper Saddle River, NJ: Prentice Hall.
- Python Software Foundation (2019) *PEP 8 — Style Guide for Python
  Code*. Available at: <https://peps.python.org/pep-0008/>
  (Accessed: 22 June 2025).
- Python Software Foundation (2024) *csv — CSV File Reading and
  Writing*. Available at: <https://docs.python.org/3/library/csv.html>
  (Accessed: 22 June 2025).

---

**Project by:** _Student Name_  
**Student ID:** _XXXXXXXX_  
**Module:** B100 Introduction to Computer Programming with Python  
**Institution:** Gisma University of Applied Sciences  
**Date:** June 2025
#   L i b r a r y _ M a n a g e m e n t _ S y s t e m  
 