# Ticket 09 — Final Verification, Security Checklist, README and Private GitHub Push

**Filename:** `docs/tickets/ticket-09-final-verification-release.md`
**Depends on:** Tickets 01–07 merged (Ticket 08 optional)
**PRD sections:** 6, 7, 8

## Purpose
Prove the finished app meets every PRD acceptance criterion, close security gaps, document how to run it, and confirm the code is safely stored in a **private** GitHub repository.

## Files to create or edit
```
docs/ACCEPTANCE_CHECKLIST.md
docs/SECURITY_CHECKLIST.md
docs/GO_LIVE_CHECKLIST.md
README.md
tests/test_reconciliation.py
tests/test_acceptance_gaps.py     (only tests that are still missing)
```

## Step-by-step
1. Branch from `main`.
2. **Full test sweep:** run everything, then the Django checks. Fix failures with the smallest change.
3. `docs/ACCEPTANCE_CHECKLIST.md`: table with columns *Criterion | Automated test name | Manual check (date) | Result*. One row for each item below.
4. **Reconciliation test** (`tests/test_reconciliation.py`): create varied movements (receipts, issues, write-off, adjustment, return); for every batch assert the stock shown by the app's helper equals the sum of its movements and is never below zero; assert dashboard counts equal alert page counts.
5. `docs/SECURITY_CHECKLIST.md` (tick each, with date):
   - GitHub repo visibility shows **Private**.
   - `git log --all -p -S"SECRET_KEY"` and a search for `.env` show no secret ever committed; no `db.sqlite3`, `.env*` or real CSV exports in the repo.
   - Each person has their own login; strong unique passwords; Staff accounts are not superusers and not in the Owner group.
   - Django admin is used only by the Owner.
   - `DEBUG=False` for any real use beyond your own desk, a fresh `DJANGO_SECRET_KEY`, correct `ALLOWED_HOSTS`.
   - Windows login password set; disk encryption (BitLocker or equivalent) on if the PC holds real stock data.
   - Weekly CSV exports and dated database copies stored on a separate drive or cloud folder; one restore test done (Ticket 06).
   - Owner has asked the regulator what controlled-drug records are required (PRD open question 1).
6. `docs/GO_LIVE_CHECKLIST.md`: opening stock imported and checked against a physical shelf count; run MedStock **alongside** the paper/Excel records for two weeks, comparing counts at least twice a week; Owner signs off with name and date.
7. `README.md`: what MedStock is (stock tracking only, never medical advice); the `src/` project layout and the rule to run all commands from the project root; requirements; first-time setup commands; how to create the `.env.local`; how to create the Owner group user and Staff users; daily start command; how to run tests; where backups go; roles table; link to the docs folder; warning that the repository must stay private.
8. Push and verify on github.com.

## Commands
```
git switch -c ticket-09-release
pytest -v
python src\manage.py check
python src\manage.py makemigrations --check
findstr "django" src\inventory\logic.py
findstr "django" src\inventory\csv_logic.py
git status
git ls-files | findstr /i "\.env db.sqlite3 .venv"
git add README.md docs tests
git commit -m "docs: acceptance, security and go-live checklists, README"
git switch main
git merge ticket-09-release
git remote -v
git push -u origin main
```
(`findstr` lines for `django` must print nothing. The `git ls-files | findstr` line must print nothing.) First push only: create the repo on github.com as **Private**, leave README/.gitignore/licence unchecked, then `git remote add origin https://github.com/YOUR-USERNAME/medstock.git` before pushing.

## Acceptance criteria (copy into the checklist)
- [ ] FEFO: batches expiring Mar (5), Jan (3), Feb (4); issue 6 takes 3 from Jan and 3 from Feb.
- [ ] Expired batches with stock are never allocated on issue.
- [ ] Issuing more than available shows `Not enough stock` and creates zero movements.
- [ ] Expiry today is usable; expiry yesterday is expired.
- [ ] Editing or deleting a `StockMovement` raises an error (object, queryset, admin).
- [ ] Unauthenticated users are redirected to login on every page.
- [ ] Staff receive HTTP 403 on Adjust, Write-off, Return to Supplier, CSV and valuation pages.
- [ ] Staff cannot issue controlled products.
- [ ] Staff never see purchase prices.
- [ ] All seven messages from PRD 3.8 appear exactly as written: `Name is required`, `Batch number is required`, `Expiry date must be in the future`, `Quantity must be a whole number of 1 or more`, `Expiry date does not match this batch`, `Not enough stock`, `Reason is required`.
- [ ] Dashboard counts match the three alert pages.
- [ ] Reconciliation test passes: stock = sum of movements for every batch, none below zero.
- [ ] `python src\manage.py check` and `makemigrations --check` are clean.
- [ ] GitHub shows the repository as **Private** and contains no secrets or database files.
- [ ] A new person can follow `README.md` from an empty folder to a running app.

## Tests to write
`tests/test_reconciliation.py` (above). `tests/test_acceptance_gaps.py`: add one test per checklist row that has no automated test yet, especially: exact-message sweep across forms, 403 sweep across every Owner URL, and "Staff page output contains no purchase price" for every Staff-visible page.

## Out of scope
New features, online hosting, PostgreSQL, synchronisation (all Phase 2; require written design first).
