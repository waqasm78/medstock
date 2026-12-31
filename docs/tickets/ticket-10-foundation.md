# Ticket 10: Foundation for Phase 2
PRD: 2.4, 3, 10.1, 10.13. Branch: `ticket-10-foundation`

## Why
Several devices will write at once, and the Phase 1 backup (copying the file) is not safe once the database uses WAL.

## Show the AI
`config/settings.py`, `requirements.txt`, `AI_RULES.md`, `scripts/verify_backup.py`, `docs/BACKUP_PROCEDURE.md`, `tests/test_acceptance_gaps.py`, `.gitignore`

## Steps
1. `requirements.txt`: `django>=5.1,<6.0`.
2. In `DATABASES["default"]` add:
   ```python
   "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 20,
               "init_command": "PRAGMA journal_mode=WAL;"},
   ```
3. Add `db.sqlite3-wal` and `db.sqlite3-shm` to `.gitignore`.
4. `scripts/backup.py`: copy the live database with `sqlite3.Connection.backup()` to `backups\medstock-YYYY-MM-DD-HHMM.sqlite3`, run `verify_backup.py` on the copy, optionally copy it to a second folder given as an argument, keep the newest 30. Exit 1 on any failure.
5. Update `docs/BACKUP_PROCEDURE.md`: use the script, never copy `db.sqlite3` by hand while the app runs. For a restore, stop the app and remove the `-wal` and `-shm` files with the damaged database (move, don't delete).
6. Create empty apps `sales`, `purchasing`, `reports` under `src/` and add them to `INSTALLED_APPS` and `config/urls.py`.
7. `inventory/money.py` (pure): `round2`, `round4`, `percent_of`, all half up.
8. Change the URL sweep in `test_acceptance_gaps.py` to walk every app's URL patterns, so new pages cannot skip the login and 403 checks.
9. Update `AI_RULES.md`: Phase 2 layout; packs only; accounts and stock are append-only; posted documents never edited; pure logic per app; messages from PRD 3.8 and 10.10.

## Done when
- [ ] All Phase 1 tests pass.
- [ ] `python scripts\backup.py` works with the server running and prints `OK`.
- [ ] Two receipts saved from two browsers at once both succeed.

## Tests
`test_backup_script.py`: backup of a temporary database is created and verified; a bad source exits 1. `test_money.py`: half-up cases such as 0.005 to 0.01.
