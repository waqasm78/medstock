# MedStock backup procedure

Run from the project root. The app can stay running while you back up.

**Never copy `db.sqlite3` by hand while the app is running.** Recent entries may still be
in `db.sqlite3-wal`, so a hand copy can be incomplete or damaged.

## Weekly (or daily)
1. In the app (Owner): **CSV / Backup**, download all three CSVs.
2. `python scripts\backup.py` must end with `OK`.
   To also copy to a second drive or cloud folder (the folder must already exist):
   `python scripts\backup.py E:\MedStockBackups`
3. Copy the CSVs to the same separate place.

Backups are saved as `backups\medstock-YYYY-MM-DD-HHMM.sqlite3`. The newest 30 are kept
in each folder. `FAIL` means no good backup was made or copied: read the message and fix it.

## Restore test (once, never over the live file)
1. `mkdir restore_test`
2. `copy backups\medstock-YYYY-MM-DD-HHMM.sqlite3 restore_test\db.sqlite3`
3. `python scripts\verify_backup.py restore_test\db.sqlite3`
4. Compare the counts with the rows in the exported CSVs.

## Real restore
1. Stop the app.
2. `mkdir damaged`
3. Move (do not delete) `db.sqlite3`, and `db.sqlite3-wal` and `db.sqlite3-shm` if present,
   into `damaged\`. A leftover `-wal` file must never sit beside a restored database.
4. `copy backups\medstock-YYYY-MM-DD-HHMM.sqlite3 db.sqlite3`
5. `python scripts\verify_backup.py db.sqlite3`, then start the app.

Anything entered after that backup must be re-entered from paper records.
Do not commit the `damaged\` folder.
