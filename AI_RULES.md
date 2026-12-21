# MedStock Project Rules
Inventory management for a medicine business in Pakistan: products, batches with
expiry dates, immutable stock ledger, and alerts.

## Stack
Python 3.12+, Django, SQLite (local, Phase 1), pytest + pytest-django, plain CSS,
no JS framework. Phase 1 is local-first: no PostgreSQL, no cloud, no sync, no APIs.

## Project layout (IMPORTANT)
- ALL application code is inside `src/`: `src/manage.py`, `src/config/`,
  `src/inventory/`, `src/templates/`, `src/static/`.
- Tests are in `tests/` (project root). `pytest.ini` sets `pythonpath = src`, so tests
  import with `from inventory.logic import ...` (never `from src.inventory...`).
- `.env.local` and `db.sqlite3` stay in the project root (never committed).
- Always label files with their full path, for example `src/inventory/logic.py`.
- Commands run from the project root: `python src\manage.py ...`, `pytest -v`.

## Strict Rules
1. One ticket at a time. Output complete files clearly labeled with file paths.
2. Business rules (FEFO, expiry, low stock, validation) live in pure Python
   functions in `src/inventory/logic.py` with NO Django imports, tested with pytest.
3. Stock is an immutable ledger. StockMovement rows are NEVER edited or deleted.
   Fix mistakes with an ADJUSTMENT movement. Stock on hand = sum of movements.
4. Use Decimal for money (PKR), never float.
5. All pages require login. Staff can receive, issue, view. Only Owner can adjust,
   write off, return to supplier, see purchase prices or valuation, export/import CSV,
   and manage users.
6. No medical, dosage, substitution, or drug-interaction advice ever.
7. Keep files simple, readable, and under ~200 lines.
8. Error messages must match PRD section 3.8 exactly.
