# MedStock

Medicine stock tracking by batch and expiry date: receive, FEFO issue, alerts and a
permanent movement ledger. **Stock tracking only. It never gives medical, dosage,
substitution or interaction advice.**

> This repository must stay **private**.

## Requirements
Windows 10/11, Python 3.12+, Git. Internet is needed only for setup.

## Layout
Application code is in `src/`, tests in `tests/`, documents in `docs/`.
`.env.local` and `db.sqlite3` sit in the project root and are never committed.
**Run every command from the project root.**

## First-time setup
```
git clone https://github.com/YOUR-USERNAME/medstock.git
cd medstock
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Create `.env.local` in the project root, pasting the key printed above:
```
DJANGO_SECRET_KEY=paste-the-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```
Then:
```
python src\manage.py migrate
python src\manage.py createsuperuser
```
If activation is blocked, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Daily start
```
.\.venv\Scripts\Activate.ps1
python src\manage.py runserver
```
Open http://127.0.0.1:8000/. Press Ctrl+C to stop.

## Users
The `migrate` step creates the `Owner` group. The superuser you created is an Owner.
Add other users at http://127.0.0.1:8000/admin/ under **Users**:

- **Staff:** set a username and password. Leave "Staff status", "Superuser status"
  and groups empty. (Django's "Staff status" means admin access, not the Staff role.)
- **Another Owner:** add the user to the `Owner` group.

## Roles
| Action | Owner | Staff |
|---|---|---|
| Dashboard, products, suppliers, alerts, history | Yes | Yes |
| Receive stock | Yes | Yes |
| Issue non-controlled products | Yes | Yes |
| Issue controlled products | Yes | No |
| Adjust, write off, return to supplier | Yes | No |
| See purchase prices | Yes | No (types it when receiving) |
| CSV export and opening-stock import | Yes | No |
| Manage users | Superuser only | No |

## Tests
```
pytest -v
python src\manage.py check
python src\manage.py makemigrations --check
```

## Backups
Weekly CSV exports plus a dated copy of `db.sqlite3` in `backups\`, copied to a separate
drive or cloud folder. See [docs/BACKUP_PROCEDURE.md](docs/BACKUP_PROCEDURE.md).

## Documents
[PRD](docs/PRD.md) · [Plan](docs/IMPLEMENTATION_PLAN.md) · [Tickets](docs/tickets/) ·
[Acceptance](docs/ACCEPTANCE_CHECKLIST.md) · [Security](docs/SECURITY_CHECKLIST.md) ·
[Go-live](docs/GO_LIVE_CHECKLIST.md)
