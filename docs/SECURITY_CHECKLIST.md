# MedStock security checklist

| Done | Check | Date |
|---|---|---|
| [ ] | GitHub shows the repository as **Private** | |
| [ ] | `git log --all -p -S"SECRET_KEY"` shows no real key value (see note 1) | |
| [ ] | `git log --all --name-only --pretty=format: \| findstr /i "\.env sqlite3 exports backups"` prints nothing | |
| [ ] | `git ls-files \| findstr /i "\.env db.sqlite3 .venv"` prints nothing | |
| [ ] | No real CSV exports or invoice drafts are in the repository | |
| [ ] | Each person has their own login and a strong, unique password | |
| [ ] | Staff accounts: not superuser, "Staff status" unticked, not in the Owner group | |
| [ ] | Only the Owner uses Django admin (`/admin/`) | |
| [ ] | The app is reachable only from this PC (see note 2) | |
| [ ] | `.env.local` has its own `DJANGO_SECRET_KEY` and correct `ALLOWED_HOSTS` | |
| [ ] | Windows login password set; BitLocker or device encryption on | |
| [ ] | Weekly CSVs and dated database copies kept on a separate drive or cloud folder | |
| [ ] | One restore test done (`BACKUP_PROCEDURE.md`) | |
| [ ] | Owner has asked the regulator what controlled-drug records are required | |

**Note 1.** The search will find the setting name `DJANGO_SECRET_KEY` and the dummy test key
in `settings.py`. Those are expected. A long random value is not: replace the key, and
remember that deleting the file does not remove it from Git history.

**Note 2.** `runserver` is a development server. Do not expose it to the internet.
With `DEBUG=False` it stops serving the CSS, and switching DEBUG off does not make it
a production server. Any use beyond your own desk needs a proper deployment (Phase 2).
