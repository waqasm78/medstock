# MedStock backup procedure

Run from the project root. Replace YYYY-MM-DD with today's date.

## Weekly
1. In the app (Owner): **CSV / Backup**, download all three CSVs.
2. Stop the server (Ctrl+C).
3. `mkdir backups` (first time only)
4. `copy db.sqlite3 backups\medstock-YYYY-MM-DD.sqlite3`
5. `python scripts\verify_backup.py backups\medstock-YYYY-MM-DD.sqlite3` must end with `OK`.
6. Copy the CSVs and the `.sqlite3` file to a **separate drive or cloud folder**. Keep at least the last four.

## Restore test (once, never over the live file)
1. `mkdir restore_test`
2. `copy backups\medstock-YYYY-MM-DD.sqlite3 restore_test\db.sqlite3`
3. `python scripts\verify_backup.py restore_test\db.sqlite3`
4. Compare the counts with the rows in the exported CSVs.

## Real restore
Stop the server, rename the damaged `db.sqlite3` (do not delete it), copy the chosen
backup to `db.sqlite3`, run the check, then start the server.
Anything entered after that backup must be re-entered from paper records.
