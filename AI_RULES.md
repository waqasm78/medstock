# MedStock Project Rules
Inventory management for a medicine business in Pakistan: products, batches with
expiry dates, immutable stock ledger, and alerts. Phase 2 adds invoices, purchases,
accounts and reports for a distributor/wholesaler (PRD section 10).

## Stack
Python 3.12+, Django 5.1+, SQLite (local, WAL mode), pytest + pytest-django, plain CSS,
no JS framework, no internet assets. No PostgreSQL, no cloud hosting, no sync, no APIs.

## Project layout (IMPORTANT)
- ALL application code is inside `src/`: `src/manage.py`, `src/config/`,
  `src/templates/`, `src/static/`, and one folder per app.
- Apps: `src/inventory/` (products, batches, stock), `src/sales/` (customers, invoices,
  returns, accounts), `src/purchasing/` (bills, supplier accounts),
  `src/reports/` (read-only, no models). `src/expenses/` arrives in ticket 21.
- Tests are in `tests/` (project root). `pytest.ini` sets `pythonpath = src`, so tests
  import with `from inventory.logic import ...` (never `from src.inventory...`).
- `.env.local` and `db.sqlite3` stay in the project root (never committed).
- Always label files with their full path, for example `src/inventory/logic.py`.
- Commands run from the project root: `python src\manage.py ...`, `pytest -v`.
- Run `python scripts\backup.py` before any `migrate`.

## Strict Rules
1. One ticket at a time. Output complete files clearly labeled with file paths.
2. Business rules live in pure Python in each app's own `logic.py` (money rounding in
   `src/inventory/money.py`), with NO Django imports, tested with pytest.
3. Stock and accounts are append-only. StockMovement and account entry rows are NEVER
   edited or deleted. Fix mistakes with a new correcting entry. Stock on hand = sum of
   movements. A balance = sum of its entries.
4. Posted documents (invoices, purchase bills) are never edited.
5. Every operation that touches stock or money runs in one `transaction.atomic()`.
6. Full packs only. No loose strips or tablets.
7. Use Decimal for money (PKR), never float. Round half up using `inventory/money.py`.
8. All pages require login. Every URL has a name. Permissions follow PRD 1.3 and 10.2,
   checked on the server. Staff pages never show cost, purchase price or profit.
9. No medical, dosage, substitution, or drug-interaction advice ever.
10. Keep files simple, readable, and under ~200 lines.
11. Error messages must match PRD sections 3.8 and 10.10 exactly.
12. Never delete or weaken an old test to make it pass.
