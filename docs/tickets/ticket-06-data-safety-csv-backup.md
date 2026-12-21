# Ticket 06 — Data Safety: CSV Export, Opening-Stock Import, SQLite Backup/Restore Check

**Filename:** `docs/tickets/ticket-06-data-safety-csv-backup.md`
**Depends on:** Tickets 01–05 merged (needs `owner_required`)
**PRD sections:** 5 (screen 10), 6 (backups), 7

## Purpose
Let the Owner export data for weekly backups, load opening stock safely (all rows validated first, all-or-nothing), and prove that a database backup can actually be restored.

## Files to create or edit
```
src/inventory/csv_logic.py         (create: pure, NO Django imports)
src/inventory/services.py          (add export_rows helpers, import_opening_stock)
src/inventory/forms.py             (upload form)
src/inventory/views.py
src/inventory/urls.py
src/templates/inventory/csv_tools.html
src/templates/base.html            (Owner-only "CSV / Backup" link)
data/sample/opening_stock_sample.csv    (fake product names only)
scripts/verify_backup.py       (create: standard library only)
docs/BACKUP_PROCEDURE.md       (create)
.gitignore                     (confirm data/exports/ and backups/ are ignored)
tests/test_csv_logic.py
tests/test_csv_views.py
tests/test_backup_script.py
```

## Step-by-step
1. Branch from `main`. Confirm `.gitignore` contains `data/exports/`, `backups/`, `db.sqlite3`.
2. **Logic first** in `csv_logic.py`:
   - `safe_cell(value)` → if text starts with `=`, `+`, `-` or `@`, prefix it with a single quote `'` so Excel will not run it as a formula (apply to text columns only, not to numeric movement quantities; decide and test).
   - `validate_opening_rows(rows, known_products, existing_batches, today)` → list of `(row_number, message)`. Checks per row, reusing `validate_receipt()` from `logic.py` for batch number, quantity and expiry: product must exist (exact name; message `Product not found`), `purchase_price` and `mrp` valid non-negative decimals (`Invalid price`), expiry format `YYYY-MM-DD` (`Invalid date`), duplicate (product, batch) inside the file, and batch already in the database (`Batch already exists`). The last rule stops a second import from doubling stock. Row 1 is the first data row; say so on screen.
3. Export views (Owner only, `@owner_required`): `products.csv`, `batches.csv` (includes purchase price, Owner only), `movements.csv`. Use Python's `csv` module, UTF-8 with BOM so Excel opens it correctly, and `Content-Disposition` filenames with the date.
4. Import view (Owner only): upload `.csv` (limit about 1 MB), read with `utf-8-sig`, require header exactly `product_name,batch_number,expiry_date,quantity,purchase_price,mrp`. Validate **every row** first. If any error: import nothing and list row numbers with messages. If all pass: one `transaction.atomic()` creating batches and `RECEIPT` movements with reference `OPENING`, `created_by` = the Owner. Show a warning before import: "Import opening stock only once."
5. `scripts/verify_backup.py <path-to-sqlite-file>`: opens the file read-only with the `sqlite3` module and prints counts of products, batches, movements; **fails (exit code 1)** if any batch's movement sum is below zero or if a movement quantity is 0.
6. `docs/BACKUP_PROCEDURE.md`: weekly steps (below) plus a one-time restore test.
7. Tests, manual check, commit.

**AI prompt:** "Implement Ticket 06. `csv_logic.py` must have no Django imports. Import is all-or-nothing. Export and import are Owner-only (HTTP 403 for Staff). Provide complete files labelled with paths and change nothing else."

## Backup and restore verification (do this once, then weekly)
Stop the server first (Ctrl+C), then:
```
mkdir backups
copy db.sqlite3 backups\medstock-2026-12-21.sqlite3
python scripts\verify_backup.py backups\medstock-2026-12-21.sqlite3
```
Restore test on a spare copy (never overwrite the live file until the test passes):
```
mkdir restore_test
copy backups\medstock-2026-12-21.sqlite3 restore_test\db.sqlite3
python scripts\verify_backup.py restore_test\db.sqlite3
```
Compare the printed counts with the numbers shown in the app and in the exported CSVs. Copy the weekly CSVs and the dated `.sqlite3` file to a **separate drive or cloud folder**. Keep at least the last four.

## Commands
```
git switch -c ticket-06-data-safety
pytest -v
python src\manage.py runserver
findstr "django" src\inventory\csv_logic.py
git status
git add src scripts docs data/sample tests .gitignore
git commit -m "feat: CSV export, opening stock import, backup verification"
git switch main
git merge ticket-06-data-safety
git push
```

## Acceptance criteria
- [ ] Staff get HTTP 403 on every export and import URL; anonymous users are redirected to login.
- [ ] `products.csv`, `batches.csv`, `movements.csv` download, open in Excel/Notepad, and row counts match the app.
- [ ] Sample import (all valid) creates the expected batches and `RECEIPT` movements, each with reference `OPENING`.
- [ ] One bad row (past expiry) → **nothing** imported; the page names the row number and shows `Expiry date must be in the future`.
- [ ] Other exact messages appear for the matching problem: `Batch number is required`, `Quantity must be a whole number of 1 or more`.
- [ ] Re-importing the same file is rejected (`Batch already exists`) and stock does not double.
- [ ] A product name starting with `=` is exported with a leading `'`.
- [ ] `verify_backup.py` exits 0 on a good copy and exits 1 on a copy with a deliberately negative batch.
- [ ] A restore test copy opens and shows the same counts as the live app.

## Tests to write
`tests/test_csv_logic.py` (pure): each row error, row numbering, duplicate inside file, existing batch, bad decimal, bad date, empty file, wrong header, `safe_cell` for `=`, `+`, `-`, `@`, normal text and empty.

`tests/test_csv_views.py`: Staff 403 on all five URLs; good file creates N movements; bad file creates zero rows; second import rejected; exported movements CSV row count equals database count.

`tests/test_backup_script.py`: build a tiny temporary SQLite file, assert exit code 0; add a negative-stock case, assert exit code 1.

## Out of scope
Automatic scheduled backups, cloud sync, online database (Phase 2).
