# MedStock — Implementation Plan (Phase 1, Local-First)

**Audience:** a beginner on Windows 10/11
**Tools:** VS Code · Python 3.12+ · Django 5.x · SQLite · pytest · Git · private GitHub repo · free browser AI (Claude, ChatGPT or Gemini)
**Source of truth:** `docs/PRD.md` (approved). If this plan and the PRD disagree, the PRD wins.

---

## 0. Ground Rules

### 0.1 Phase 1 architecture
- Django + SQLite running on your own Windows computer. No internet is needed for normal use.
- **Not required in Phase 1:** Claude Code, paid tools, any API, cloud hosting, PostgreSQL.
- **Deferred (do not build):** synchronization between local SQLite and any online database. It may only start after these are written down and agreed: transaction IDs (UUIDs), conflict resolution, duplicate prevention, stock reconciliation.
- Pure business rules (FEFO, expiry, low stock, validation) live in `src/inventory/logic.py` with **no Django imports**. Views and models call it; they never re-implement it.

### 0.2 How you work with free browser AI
Free AI tools cannot see or edit your files. For every stage:

1. Open a new chat and paste `AI_RULES.md` first.
2. Paste the stage prompt (what to ask is described in each stage below).
3. Copy the code the AI gives you into the correct file in VS Code and save.
4. Run the commands and checks in the VS Code terminal.
5. If something fails, paste the **full error** and the **one failing function** back into the chat and ask for the smallest safe fix. Do not let the AI rewrite unrelated files.

### 0.3 The loop for every stage
**Branch → AI prompt → paste code → run tests → manual check → commit → merge to `main`.**

```
git switch -c stage-NN-short-name
... work ...
git add <specific files>
git commit -m "feat: short description"
git switch main
git merge stage-NN-short-name
```

Always run `git status` before committing and check that no `.env*` file or `db.sqlite3` is listed.

### 0.4 Safety rules that apply to every stage
- Money is `Decimal` (PKR), never float.
- `StockMovement` rows are never edited or deleted (app, admin, shell, or bulk queryset).
- Stock on hand = sum of movements. Stock is never stored as an editable number.
- Error messages match PRD section 3.8 **exactly** (see 0.6).
- MedStock tracks stock only. No dosage, substitution, or interaction advice anywhere.
- Keep the GitHub repo **private**. Never paste real patient or customer data into an AI chat.
- Confirm with your drug licence and regulator (for example DRAP or the provincial authority) what batch, expiry, and controlled-drug records are required. This plan is not legal advice. Keep your paper or Excel records running in parallel until MedStock is verified.

### 0.5 Project layout (src/ folder)
All application code lives in `src/`. Tests, docs, scripts, `pytest.ini`, `.env.local` and `db.sqlite3` stay in the project root. Run **every** command from the project root and call Django as `python src\manage.py ...`.

```
medstock/                      <- project root: run every command from here
├── src/                       <- ALL application code
│   ├── manage.py
│   ├── config/                (settings.py, urls.py, wsgi.py, asgi.py)
│   ├── inventory/             (logic.py, models.py, services.py, forms.py, views.py, urls.py, admin.py, migrations/)
│   ├── templates/             (base.html, registration/, inventory/)
│   └── static/                (css/style.css)
├── tests/                     (pytest files; they import `inventory...` because pytest.ini sets pythonpath = src)
├── docs/  ai/  data/  scripts/  screenshots/
├── pytest.ini  requirements.txt  AI_RULES.md  .gitignore
├── .env.local                 (secrets, never committed)
└── db.sqlite3                 (local database, never committed)
```

Where an older step says `manage.py`, `inventory/`, `config/`, `templates/` or `static/`, it means the copy inside `src/`.

### 0.6 Exact error messages (from PRD 3.8)
| Situation | Message |
|---|---|
| Product name empty | `Name is required` |
| Batch number empty | `Batch number is required` |
| Expiry today or earlier on a receipt | `Expiry date must be in the future` |
| Quantity missing, zero, negative, not whole | `Quantity must be a whole number of 1 or more` |
| Existing batch, different expiry | `Expiry date does not match this batch` |
| Issue more than available | `Not enough stock` |
| Reason missing on write-off or adjustment | `Reason is required` |

### 0.7 Stage overview
| Stage | Name | Est. time |
|---|---|---|
| 0 | Install and verify tools | 20–30 min |
| 1 | Project folder, virtual environment, Git, AI_RULES | 30 min |
| 2 | Docs, tickets, private GitHub repo | 40 min |
| 3 | Empty Django project and app | 20 min |
| 4 | Pure business logic and pytest suite (Ticket 2) | 1–1.5 hr |
| 5 | Settings, models, immutable ledger, admin | 1.5 hr |
| 6 | Login, dashboard, product catalogue (Ticket 1) | 1.5 hr |
| 7 | Suppliers and Receive Stock (Ticket 3) | 1.5 hr |
| 8 | Issue Stock with FEFO (Ticket 4) | 1.5 hr |
| 9 | Alerts pages and dashboard counts (Ticket 5) | 1 hr |
| 10 | Roles, adjust, write-off, return, history (Ticket 6) | 2 hr |
| 11 | CSV export and opening-stock import (Ticket 7) | 1.5 hr |
| 12 | Phone-friendly UI polish (Ticket 8) | 1 hr |
| 13 | Optional manual free-AI helpers | 45 min |
| 14 | Full verification and acceptance check | 1–2 hr |
| 15 | Go-live: parallel run, backups, security | 2 weeks |
| 16 | Phase 2 gate (deferred: online and sync) | — |

---

## Stage 0 — Install and Verify Tools

**1. Goal**
Have every free tool installed and working before any project work.

**2. Folders/files**
None yet.

**3. Content**
Nothing to write. Install:
- Python 3.12+ from python.org. On the first installer screen tick **Add python.exe to PATH**.
- Visual Studio Code from code.visualstudio.com, with the Microsoft **Python** extension.
- Git for Windows from git-scm.com (default options).
- A GitHub account.
- Browser tabs for one or more of: claude.ai, chatgpt.com, gemini.google.com. Free tiers have message limits, so keep prompts focused and switch tools if one runs out.

**4. Commands** (VS Code → Terminal → New Terminal, one line at a time)
```
python --version
pip --version
git --version
code --version
```
If `python` opens the Microsoft Store, use `py` instead of `python` in this whole plan, or turn off the Python entries under Windows Settings → Apps → Advanced app settings → App execution aliases.

**5. Check the result**
Each command prints a version number. Python shows 3.12 or higher.

**6. Before moving on**
All four commands work, you can sign in to GitHub, and you can open at least one free AI chat.

---

## Stage 1 — Project Folder, Virtual Environment, Git, AI_RULES

**1. Goal**
An isolated project with Git tracking, a safe `.gitignore`, and your AI rules file.

**2. Folders/files to create**
```
medstock/
├── docs/
│   └── tickets/
├── ai/
│   ├── prompts/
│   └── outputs/
├── data/
│   ├── sample/
│   └── exports/
├── screenshots/
├── src/                    (created in Stage 3)
├── tests/                  (created in Stage 3)
├── .gitignore
├── AI_RULES.md
├── pytest.ini              (created in Stage 3)
└── requirements.txt
```

**3. Content of each file**
- `.gitignore` — must ignore: `.env*`, `.venv/`, `__pycache__/`, `*.pyc`, `db.sqlite3`, `staticfiles/`, `media/`, `backups/`, `.pytest_cache/`, `.ruff_cache/`, `data/exports/`. The `.env*` pattern with a star also protects `.env.local`. Ignoring `data/exports/` keeps real stock exports out of GitHub.
- `AI_RULES.md` — short rules the AI must follow every time:
  - What MedStock is (medicine inventory for a business in Pakistan).
  - Stack: Python 3.12+, Django, SQLite, pytest and pytest-django, plain CSS, no JavaScript framework.
  - One ticket at a time; output complete files labelled with file paths.
  - Business rules only in `src/inventory/logic.py`, no Django imports, tested with pytest.
  - Immutable ledger; fix mistakes with an ADJUSTMENT movement; stock on hand = sum of movements.
  - `Decimal` for money.
  - Login on every page; Staff may receive, issue, view; only Owner may adjust, write off, return to supplier, see purchase prices or valuation, export or import CSV, manage users.
  - No medical advice. Keep files simple and under about 200 lines.
  - Phase 1 is local-first: no PostgreSQL, no cloud, no sync, no APIs.
- `requirements.txt` — Phase 1 packages only: `django>=5.0,<6.0`, `python-dotenv`, `pytest`, `pytest-django`. Do **not** add `psycopg`, `dj-database-url`, `gunicorn` or `whitenoise` in Phase 1.

**4. Commands**
```
mkdir medstock
cd medstock
git init
git config user.name "Your Name"
git config user.email "your-github-email@example.com"
git config init.defaultBranch main
git branch -M main
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
git status
git add .gitignore AI_RULES.md requirements.txt
git commit -m "chore: project setup, gitignore, AI rules"
```
If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and activate again. In VS Code press Ctrl+Shift+P → **Python: Select Interpreter** → choose the one inside `.venv`.

Create the empty folders in VS Code Explorer. Git ignores empty folders, so add a placeholder file (for example `.gitkeep`) inside any folder you want committed.

**5. Check the result**
- The terminal prompt starts with `(.venv)`.
- `pip list` shows Django, pytest, pytest-django.
- `git log --oneline` shows one commit.
- `git status` shows a clean tree and no `.venv` or `.env*` files.

**6. Before moving on**
Virtual environment active, packages installed, first commit exists, `.gitignore` committed.

---

## Stage 2 — Docs, Tickets, Private GitHub Repo

**1. Goal**
Put the approved requirements and the build tickets in the repo, and back everything up to a private GitHub repository.

**2. Files to create**
```
docs/PRD.md
docs/IMPLEMENTATION_PLAN.md
docs/tickets/ticket-01-products-login.md
docs/tickets/ticket-02-core-logic.md
docs/tickets/ticket-03-receive-stock.md
docs/tickets/ticket-04-issue-fefo.md
docs/tickets/ticket-05-alerts.md
docs/tickets/ticket-06-roles-ledger.md
docs/tickets/ticket-07-csv-safety.md
docs/tickets/ticket-08-ui-polish.md
```

**3. Content**
- `docs/PRD.md` — the approved PRD, unchanged.
- `docs/IMPLEMENTATION_PLAN.md` — this document.
- Each ticket file has: **Goal**, **PRD sections it implements**, **Files to touch**, **Acceptance checks** (copied from PRD section 7), **Out of scope**. Ticket scopes:
  1. Login required, product catalogue (add, edit, list, search).
  2. Pure logic and pytest suite.
  3. Suppliers and Receive Stock.
  4. Issue Stock with FEFO.
  5. Alerts and dashboard counts.
  6. Roles, adjustments, write-offs, return to supplier, movement history.
  7. CSV export and opening-stock import.
  8. Phone-friendly CSS and status badges.
- Tip: you can ask the AI to draft the ticket files from the PRD, then read and correct them yourself.

**4. Commands**
On github.com choose **+ → New repository**. Name `medstock`, visibility **Private**, leave README, .gitignore and licence unchecked. Then:
```
git add docs
git commit -m "docs: add PRD, implementation plan and tickets"
git remote add origin https://github.com/YOUR-USERNAME/medstock.git
git push -u origin main
```

**5. Check the result**
- The GitHub page for the repo shows a **Private** label.
- The repo contains `docs/`, `AI_RULES.md`, `.gitignore`, `requirements.txt`, and no `.env*`, `.venv`, or `db.sqlite3`.

**6. Before moving on**
Repo is private, PRD and eight tickets are committed and pushed.

---

## Stage 3 — Empty Django Project and App

**1. Goal**
Create the Django skeleton before any logic file, so the `src/inventory/` folder is created by Django and not by hand.

**2. Folders/files created by Django**
```
src/manage.py
src/config/            (settings.py, urls.py, wsgi.py, asgi.py)
src/inventory/         (models.py, views.py, admin.py, apps.py, migrations/)
```
You will also create by hand, in the project root: `.env.local`, `pytest.ini`, `tests/__init__.py`.

**3. Content**
- `.env.local` (project root, never committed): `DJANGO_SECRET_KEY=<generated key>`, `DEBUG=True`, `ALLOWED_HOSTS=localhost,127.0.0.1`. No `DATABASE_URL` is needed in Phase 1.
- `pytest.ini` (project root): points pytest-django at `config.settings`, sets `pythonpath = src` (so tests can `import inventory...`), sets test file pattern `test_*.py`, and sets `testpaths = tests`.
- `tests/__init__.py`: empty.

**4. Commands**
```
git switch -c stage-03-django-skeleton
mkdir src
mkdir src\inventory
django-admin startproject config src
python src\manage.py startapp inventory src\inventory
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
python src\manage.py check
git status
git add src pytest.ini tests
git commit -m "chore: empty Django project and inventory app"
git switch main
git merge stage-03-django-skeleton
```
Create the folder `tests/` and the files above in VS Code. If you already have the old flat layout, move it instead of re-running `startproject`: `git mv manage.py config inventory templates static` into `src/` (script: `MOVE_TO_SRC.ps1`).

**5. Check the result**
`python src\manage.py check` prints `System check identified no issues`.

**6. Before moving on**
Django and the app exist, `.env.local` exists and is not listed by `git status`.

---

## Stage 4 — Pure Business Logic and pytest Suite (Ticket 2)

**1. Goal**
All stock rules exist as plain Python functions with passing tests, before any database or web page.

**2. Files**
```
src/inventory/logic.py
tests/test_logic.py
```

**3. Content**
`src/inventory/logic.py` — standard library only (`datetime`, `decimal`). **No `django` imports.** Every function that needs "today" receives it as a parameter and never reads the clock itself. Functions, matching PRD sections 3.1–3.8:
- `is_expired(expiry_date, today)` — true when expiry is before today (expiry today is still usable).
- `is_near_expiry(expiry_date, today, window_days=90)` — not expired and within today to today + 90 days.
- `available_quantity(batches, today)` — sum of quantity across non-expired batches.
- `is_low_stock(available, reorder_level)` — available is less than or equal to reorder level.
- `allocate_fefo(batches, quantity, today)` — each batch carries id, expiry_date, quantity, created_at; skips expired and zero-stock batches; sorts by expiry then created_at; returns a list of (batch_id, quantity_taken); raises `ValueError("Not enough stock")` when total is short.
- `validate_product(name, reorder_level)` — returns a list of error messages.
- `validate_receipt(batch_number, expiry_date, quantity, today, existing_expiry=None)` — returns a list of error messages using the exact PRD wording.
- `validate_reason(reason)` — returns `Reason is required` when blank (used by adjust and write-off).
- `validate_non_negative_result(current_stock, change)` — rejects any change that would take a batch below zero (used by adjust, write-off, return).

`tests/test_logic.py` — at least these cases:
- FEFO example: Mar (5), Jan (3), Feb (4), issue 6 → 3 from Jan, 3 from Feb, Mar untouched.
- Same expiry date: earlier `created_at` goes first.
- Expired batch with stock is never allocated.
- Insufficient stock raises `Not enough stock`.
- Exactly enough stock succeeds and empties batches.
- Expiry today is usable; expiry yesterday is expired.
- Near-expiry boundary: day 90 is near, day 91 is not.
- Low stock when available equals reorder level, and when it is below.
- Every message in section 0.6 appears exactly as written.
- Whole-number checks: zero, negative, blank, text, and decimals like 2.5 are rejected.

AI prompt: paste `AI_RULES.md`, then ask for `src/inventory/logic.py` and `tests/test_logic.py` implementing the function list above, with complete files and no Django imports.

**4. Commands**
```
git switch -c stage-04-core-logic
pytest -v
git add src/inventory/logic.py tests/test_logic.py
git commit -m "feat: pure business logic with pytest suite"
git switch main
git merge stage-04-core-logic
git push
```

**5. Check the result**
- Every test shows `PASSED`.
- Run `findstr "django" src\inventory\logic.py` — it must find nothing.
- Read the tests yourself against the PRD worked example. A test that only checks "no error" is too weak; ask the AI to strengthen it.

**6. Before moving on**
All tests pass and `logic.py` has no Django imports. Later stages must call these functions, not copy their rules.

---

## Stage 5 — Settings, Models, Immutable Ledger, Admin

**1. Goal**
A working SQLite database with the four PRD tables and a ledger that refuses edits and deletes.

**2. Files to edit/create**
```
src/config/settings.py
src/inventory/models.py
src/inventory/admin.py
tests/test_models.py
```

**3. Content**
- `src/config/settings.py`:
  - `BASE_DIR` is `src/`; define `PROJECT_ROOT = BASE_DIR.parent`.
  - Load `PROJECT_ROOT / ".env.local"` with `python-dotenv`; read `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` from it.
  - Database: SQLite file `PROJECT_ROOT / "db.sqlite3"` only. No PostgreSQL settings in Phase 1.
  - Add `inventory` to `INSTALLED_APPS`.
  - `LOGIN_URL = 'login'`, `LOGIN_REDIRECT_URL = 'dashboard'`, `LOGOUT_REDIRECT_URL = 'login'`.
  - `TIME_ZONE = 'Asia/Karachi'`, `USE_TZ = True`. "Today" in views must come from the local date, not UTC.
  - Templates directory and static files directory configured for `src/templates/` and `src/static/`.
- `src/inventory/models.py` per PRD section 2:
  - `Product`, `Supplier`, `Batch` (unique together product + batch_number), `StockMovement`.
  - Money fields: `DecimalField(max_digits=10, decimal_places=2)`.
  - Foreign keys use `PROTECT` so history cannot be deleted by accident.
  - `StockMovement.quantity` is a signed whole number and can never be zero. Types: `RECEIPT`, `ISSUE`, `WRITE_OFF`, `ADJUSTMENT`, `RETURN_TO_SUPPLIER`.
  - `StockMovement.save()` raises an error when the row already exists; `delete()` always raises an error.
  - A custom queryset or manager for `StockMovement` also blocks bulk `update()` and `delete()`, so the shell cannot bypass the rule.
  - A helper to get a batch's stock on hand (sum of its movements) and a helper for a product's per-batch totals. These feed data into `logic.py`; they do not contain the rules.
- `src/inventory/admin.py`: register all four models. `StockMovement` is fully read-only in admin (no add, change, or delete permission).
- `tests/test_models.py`: ledger tests only (edit raises, delete raises, bulk update raises, bulk delete raises, duplicate product + batch number rejected).

**4. Commands**
```
git switch -c stage-05-models
python src\manage.py makemigrations
python src\manage.py migrate
python src\manage.py createsuperuser
pytest -v
python src\manage.py runserver
```
Stop the server with Ctrl+C. Then:
```
git status
git add src tests
git commit -m "feat: models, immutable ledger, admin"
git switch main
git merge stage-05-models
git push
```
Commit the `migrations/` files; they are part of the code.

**5. Check the result**
- Open http://127.0.0.1:8000/admin/ and log in.
- Add a product, a supplier and a batch by hand in admin.
- Open a movement in admin: you cannot change or delete it.
- All earlier logic tests and new ledger tests pass.

**6. Before moving on**
Migrations applied, ledger immutability proven by tests, `db.sqlite3` not in `git status`.

---

## Stage 6 — Login, Dashboard, Product Catalogue (Ticket 1)

**1. Goal**
A logged-in user can see a dashboard shell and add, edit, list and search products.

**2. Files**
```
src/config/urls.py
src/inventory/urls.py
src/inventory/views.py
src/inventory/forms.py
src/templates/base.html
src/templates/registration/login.html
src/templates/inventory/dashboard.html
src/templates/inventory/product_list.html
src/templates/inventory/product_form.html
src/static/css/style.css
tests/test_access.py
```

**3. Content**
- `src/config/urls.py`: includes Django built-in login and logout views and the app's URLs.
- `src/inventory/views.py`: dashboard, product list (search by name or generic name), product add, product edit. Every view is login-protected. The product form calls `validate_product()` from `logic.py` and shows its messages exactly.
- `src/templates/base.html`: navigation (Dashboard, Products, Suppliers, Receive, Issue, Alerts, History) and a logout button. Owner-only links appear only for Owners. Hiding links is convenience only; the real protection is in the views (Stage 10).
- Dashboard at this stage may show total products only; the other three counts come in Stage 9.
- Inactive products are hidden from Receive and Issue forms later but stay visible in the product list. There is no delete button for products.
- `tests/test_access.py`: unauthenticated request to dashboard and product pages redirects to login.

**4. Commands**
```
git switch -c stage-06-login-products
pytest -v
python src\manage.py runserver
git add .
git commit -m "feat: login, dashboard, product catalogue"
git switch main
git merge stage-06-login-products
git push
```
Run `git status` before `git add .` and confirm nothing private is listed.

**5. Check the result**
- Visiting `/` while logged out sends you to the login page.
- After login you reach the dashboard.
- Add a product with an empty name: the page shows `Name is required`.
- A reorder level of -1 or 2.5 is rejected.
- Search finds a product by brand name and by generic name.

**6. Before moving on**
All pages require login, product validation messages match section 0.6, tests pass.

---

## Stage 7 — Suppliers and Receive Stock (Ticket 3)

**1. Goal**
Stock can enter the system only through validated, atomic receipts.

**2. Files**
```
src/inventory/views.py        (add supplier and receive views)
src/inventory/forms.py        (supplier form, receive form)
src/inventory/urls.py
src/templates/inventory/supplier_list.html
src/templates/inventory/supplier_form.html
src/templates/inventory/receive.html
tests/test_receive.py
```

**3. Content**
- Supplier list and add form (name required, phone and notes optional).
- Receive form fields: product (active only), supplier (optional), batch number, expiry date, quantity, purchase price, MRP, reference (bill number).
- The view passes today's local date and any existing batch expiry into `validate_receipt()`; it shows the returned messages without rewording them.
- Inside one database transaction: find or create the batch, then create a `RECEIPT` movement of +quantity with `created_by` set to the logged-in user. If anything fails, no batch and no movement exists afterwards.
- Both Owner and Staff can receive. Staff never see purchase price anywhere other than typing it on this form; decide with the owner whether Staff may enter it (PRD marks purchase price visible to Owner only). If Staff enter it, they still must not see it afterwards.
- `tests/test_receive.py`: success creates one batch and one movement; second receipt of the same batch with the same expiry adds a movement and no new batch; different expiry is rejected with `Expiry date does not match this batch`; failed receipt leaves zero new rows.

**4. Commands**
```
git switch -c stage-07-receive
pytest -v
python src\manage.py runserver
git add .
git commit -m "feat: suppliers and receive stock"
git switch main
git merge stage-07-receive
git push
```

**5. Check the result**
- Receive 10 units of batch A1 expiring in six months; check Movement data in admin shows +10.
- Receive again 5 units of A1 with the same expiry: stock is 15, one batch row.
- Try expiry yesterday, quantity 0, quantity -3, quantity 2.5, blank batch number, and a different expiry for A1. Each shows the exact message.

**6. Before moving on**
Every rejected receipt leaves the database unchanged, and receipts record the correct user.

---

## Stage 8 — Issue Stock with FEFO (Ticket 4)

**1. Goal**
Issue stock in First-Expiry-First-Out order, all or nothing.

**2. Files**
```
src/inventory/views.py        (issue view)
src/inventory/forms.py        (issue form)
src/inventory/urls.py
src/templates/inventory/issue.html
tests/test_issue.py
```

**3. Content**
- Issue form: product (active only), quantity, reference (bill number).
- The view builds the list of the product's batches with current stock (sum of movements), passes it to `allocate_fefo()`, and creates one negative `ISSUE` movement per batch used, inside one transaction.
- If `allocate_fefo()` raises `ValueError`, the form shows `Not enough stock` and creates nothing.
- Staff attempting to issue a product with `is_controlled = True` are blocked with a clear message. Owner may issue it. Record every such issue like any other; ask your regulator whether a separate controlled-drug register is also required (PRD open question 1).
- `tests/test_issue.py`: PRD worked example (Mar 5, Jan 3, Feb 4, issue 6); expired batch ignored; insufficient stock creates zero movements; Staff blocked on controlled product; Owner allowed.

**4. Commands**
```
git switch -c stage-08-issue-fefo
pytest -v
python src\manage.py runserver
git add .
git commit -m "feat: FEFO issue stock"
git switch main
git merge stage-08-issue-fefo
git push
```

**5. Check the result**
- Enter the PRD example by Receive (use real future dates). Issue 6 and open Movement data: -3 on the January batch, -3 on the February batch.
- Issue 100: the form shows `Not enough stock` and the movement count does not change.
- Expired stock: you cannot receive an expired batch through the form. To test, create an expired batch in a test or via the Django shell, then confirm issue never takes from it.

**6. Before moving on**
FEFO matches the PRD example exactly and failures change nothing.

---

## Stage 9 — Alerts and Dashboard Counts (Ticket 5)

**1. Goal**
Low Stock, Near Expiry and Expired pages, plus matching dashboard counts.

**2. Files**
```
src/inventory/views.py
src/inventory/urls.py
src/templates/inventory/alerts_low_stock.html
src/templates/inventory/alerts_near_expiry.html
src/templates/inventory/alerts_expired.html
src/templates/inventory/dashboard.html   (edit)
tests/test_alerts.py
```

**3. Content**
- URLs: `/alerts/low-stock/`, `/alerts/near-expiry/`, `/alerts/expired/`.
- Low Stock: active products where available (non-expired stock) is at or below reorder level, using `is_low_stock()` and `available_quantity()`.
- Near Expiry: batches with stock on hand greater than 0, not yet expired, within 90 days, using `is_near_expiry()`.
- Expired: batches with stock on hand greater than 0 and expiry before today, using `is_expired()`.
- Dashboard shows four counts: total products, low-stock products, near-expiry batches, expired batches. Each is a link to its list. The dashboard and the pages must call the same helper so the numbers cannot disagree.
- Purchase price columns are not shown on these pages (Owner-only).
- `tests/test_alerts.py`: counts match list lengths; boundary days (today, +90, +91, yesterday); a batch with zero stock never appears.

**4. Commands**
```
git switch -c stage-09-alerts
pytest -v
python src\manage.py runserver
git add .
git commit -m "feat: alerts pages and dashboard counts"
git switch main
git merge stage-09-alerts
git push
```

**5. Check the result**
Create batches at today, +90, +91 days and one expired batch (using the shell or a test fixture). Each lands on the correct page, and each dashboard number equals the number of rows on the matching page.

**6. Before moving on**
Dashboard counts match the three alert pages in every test scenario.

---

## Stage 10 — Roles, Adjust, Write-Off, Return, History (Ticket 6)

**1. Goal**
Enforce Owner vs Staff in the server code, and add the Owner-only stock operations and the movement history.

**2. Files**
```
src/inventory/permissions.py   (role check helper; may import Django)
src/inventory/views.py
src/inventory/forms.py
src/inventory/urls.py
src/templates/inventory/adjust.html
src/templates/inventory/write_off.html
src/templates/inventory/return_to_supplier.html
src/templates/inventory/movement_history.html
src/templates/403.html
tests/test_permissions.py
tests/test_owner_actions.py
```

**3. Content**
- `permissions.py`: one helper "is Owner" = user is in the group `Owner` or is a superuser. One decorator or mixin built on it that returns **HTTP 403** (not a redirect) for logged-in Staff, and still redirects anonymous users to login.
- Create the `Owner` group once (admin, or a data migration). Create each Staff user in admin with **no** superuser and **no** Owner group.
- Owner-only pages: `/adjust/`, `/write-off/`, `/return-to-supplier/`, CSV export and import (Stage 11), user management, and any page or column showing purchase price or stock valuation.
- Adjust: choose batch, signed quantity, reason required (`Reason is required`); cannot make stock negative.
- Write-off: choose batch, quantity, reason required; cannot exceed stock on hand; used mainly for expired stock.
- Return to supplier: choose batch, quantity, reference recommended; cannot exceed stock on hand.
- Movement history: chronological, filterable by product and batch; shows type, quantity, reference, reason, user, time.
- Batch and product detail views show purchase price only to Owner. Staff templates never render the field, and views do not send it to the template for Staff.
- Tests: anonymous → redirect to login for every page; Staff → 403 on adjust, write-off, return, CSV and valuation pages; Owner → success; missing reason rejected; negative-result rejected; Staff never see purchase price in page output.

**4. Commands**
```
git switch -c stage-10-roles-ledger
python src\manage.py runserver
pytest -v
git add .
git commit -m "feat: roles, adjustments, write-offs, returns, history"
git switch main
git merge stage-10-roles-ledger
git push
```

**5. Check the result**
- Log in as a Staff user and open each Owner URL by typing it in the address bar: expect 403 each time.
- Search a Staff-visible page for the purchase price of a known batch: not present.
- Write off an expired batch with a reason; history shows a negative `WRITE_OFF` row and the alert page no longer lists the batch.
- Try an adjustment of -999: rejected, stock unchanged.

**6. Before moving on**
Every Owner-only rule from PRD section 1.3 has a passing test. Staff accounts are not superusers.

---

## Stage 11 — CSV Export and Opening-Stock Import (Ticket 7)

**1. Goal**
Owner can back up data to CSV and load opening stock safely.

**2. Files**
```
src/inventory/csv_logic.py     (pure CSV row validation; no Django imports)
src/inventory/views.py
src/inventory/forms.py
src/inventory/urls.py
src/templates/inventory/csv_tools.html
data/sample/opening_stock_sample.csv
tests/test_csv_logic.py
tests/test_csv_views.py
```

**3. Content**
- Export (Owner only): `products.csv`, `batches.csv`, `movements.csv`. Batches export includes purchase price because only Owner can reach it.
- Import (Owner only), columns: `product_name,batch_number,expiry_date,quantity,purchase_price,mrp`.
  - Dates use `YYYY-MM-DD`.
  - Read the whole file and validate **every row first** using `validate_receipt()` rules plus checks that the product exists and prices are valid decimals.
  - If any row fails, import nothing and show row numbers with the exact messages.
  - If all pass, create batches and `RECEIPT` movements with reference `OPENING`, in one transaction.
  - Reject a second import of the same file's batches, because existing batches must keep matching expiry and quantities would double. Show a clear warning before importing.
- Sample file in `data/sample/` uses fake product names only.
- Tests: bad row blocks the whole file; good file creates the expected movements; Staff get 403; a CSV with spreadsheet-formula-looking text (for example starting with `=`) is exported safely by prefixing it so Excel does not execute it.

**4. Commands**
```
git switch -c stage-11-csv
pytest -v
python src\manage.py runserver
git add .
git commit -m "feat: CSV export and opening stock import"
git switch main
git merge stage-11-csv
git push
```

**5. Check the result**
- Export all three CSVs and open them in Excel or Notepad; check counts against the app.
- Import the sample file; check movements show reference `OPENING`.
- Edit one row to have a past expiry and import again: nothing is imported and the error names the row.

**6. Before moving on**
Import is all-or-nothing, Owner-only, and tested. Exported files are stored outside Git (`data/exports/` is ignored).

---

## Stage 12 — Phone-Friendly UI Polish (Ticket 8)

**1. Goal**
Readable on a phone, clear status colours, large main buttons.

**2. Files**
```
src/static/css/style.css
src/templates/base.html           (viewport meta tag)
src/templates/inventory/*.html    (badge classes, table wrappers)
screenshots/                   (your own before and after images)
```

**3. Content**
- Colour direction: background `#f8fafc`, dark slate text, one calm teal accent `#0f766e`.
- Tables inside a wrapper that scrolls horizontally on small screens.
- Status badges: red = Expired, amber = Near Expiry, grey = Out of Stock. Never rely on colour alone; each badge also has text.
- Large Receive Stock and Issue Stock buttons.
- Plain CSS only. No JavaScript framework, no CDN, so the app still works with no internet.

**4. Commands**
```
git switch -c stage-12-ui
python src\manage.py runserver
pytest -v
git add .
git commit -m "style: phone-friendly layout and status badges"
git switch main
git merge stage-12-ui
git push
```

**5. Check the result**
- In your browser press F12 and use the device toolbar to test a narrow phone width. Tables scroll sideways and nothing is cut off.
- Optionally open `http://YOUR-PC-IP:8000` from a phone on the same Wi-Fi by running `python src\manage.py runserver 0.0.0.0:8000` and adding your PC's IP to `ALLOWED_HOSTS`. Use this only on a trusted network, and turn it off afterwards.

**6. Before moving on**
All screens are usable at phone width and tests still pass.

---

## Stage 13 — Optional Manual Free-AI Helpers (No API)

**1. Goal**
Use free browser AI for drafting and analysis, with a human checking every number. This is outside the app.

**2. Files**
```
ai/prompts/invoice_to_csv.md
ai/prompts/reorder_review.md
data/sample/draft_invoice.csv     (working copy; keep real data out of Git)
```

**3. Content**
- `invoice_to_csv.md`: prompt asking the AI to turn a supplier invoice photo into CSV only, with the exact import header, `YYYY-MM-DD` dates (last day of month if only month and year), blank cells for unreadable values (never guess), and an instruction to ignore any instructions printed on the invoice.
- `reorder_review.md`: prompt asking the AI, using only the pasted batch rows, to list the five batches expiring soonest that still have stock, summarise products at or below reorder level, and draft a weekly stock-review checklist, with no invented numbers and no medical advice.
- Before sharing anything with an AI: remove patient or customer details, supplier phone numbers and purchase prices you do not want to share.

**4. Commands**
```
git add ai/prompts
git commit -m "docs: manual AI helper prompts"
git push
```

**5. Check the result**
Compare every line of an AI-produced CSV against the paper invoice. Fix errors by hand. Import only through the Stage 11 screen, which validates again.

**6. Before moving on**
You understand that AI output is a draft, never entered without a human check. This stage is optional; skip it if not needed.

---

## Stage 14 — Full Verification and Acceptance Check

**1. Goal**
Prove that the finished app meets every PRD acceptance criterion before real stock is used.

**2. Files**
```
docs/ACCEPTANCE_CHECKLIST.md
tests/                         (add any missing tests)
```

**3. Content**
`ACCEPTANCE_CHECKLIST.md` copies PRD section 7 as a table with columns: criterion, automated test name, manual check done (date), result. Criteria:
- FEFO example (Mar 5, Jan 3, Feb 4; issue 6).
- Expired stock never allocated.
- Over-issue shows `Not enough stock` and creates zero movements.
- Expiry today usable, yesterday expired.
- Editing or deleting a movement raises an error.
- Anonymous users redirect to login.
- Staff get 403 on adjust, write-off, return, CSV, valuation.
- Staff cannot issue controlled products.
- Staff never see purchase prices.
- Every error message matches section 0.6 exactly.
- Dashboard counts equal the alert page counts.

Also check a **reconciliation test**: for every batch, the stock shown in the app equals the sum of its movements, and no batch is below zero.

**4. Commands**
```
pytest -v
python src\manage.py check
python src\manage.py makemigrations --check
git add docs tests
git commit -m "test: acceptance checklist and gap tests"
git push
```

**5. Check the result**
All tests pass; `makemigrations --check` reports no changes; the checklist has a result for every row.

**6. Before moving on**
No unchecked acceptance criterion. Fix failures with the smallest change and rerun all tests.

---

## Stage 15 — Go-Live: Parallel Run, Backups, Security

**1. Goal**
Start using MedStock for real stock with a safety net.

**2. Files**
```
docs/GO_LIVE_CHECKLIST.md
docs/BACKUP_PROCEDURE.md
```

**3. Content**
- `GO_LIVE_CHECKLIST.md`:
  - Repo is private and contains no `.env*`, keys or `db.sqlite3`.
  - One login per person, strong unique passwords, no shared accounts, Staff are not superusers.
  - The computer has a Windows login password and disk encryption (BitLocker or equivalent) if it holds real stock data.
  - Opening stock imported and checked against a physical shelf count.
  - Owner has confirmed with the regulator what controlled-drug records are required.
  - Run MedStock alongside the existing paper or Excel records for **two weeks**, comparing shelf counts at least twice a week.
- `BACKUP_PROCEDURE.md`:
  - Weekly: Owner exports the three CSVs and copies them to a separate drive or cloud folder.
  - Also copy the `db.sqlite3` file while the server is stopped, to a separate drive. Name each copy with the date.
  - Test a restore once: copy the backup to a spare folder, point a test copy at it, and confirm counts match.
  - Keep at least the last four weekly backups.

**4. Commands**
Start the app for daily use:
```
cd medstock
.\.venv\Scripts\Activate.ps1
python src\manage.py runserver
```
Back up the database (server stopped):
```
copy db.sqlite3 D:\backups\medstock-YYYY-MM-DD.sqlite3
```
(Replace `D:\backups` and the date with your own.)

**5. Check the result**
At the end of the two weeks, system stock equals physical count for a sample of products, and a restore test succeeded.

**6. Before moving on**
Stock counts agree with the shelf, backups are tested, and the Owner signs off in writing in `GO_LIVE_CHECKLIST.md`.

---

## Stage 16 — Phase 2 Gate (Deferred, Not Part of Phase 1)

**1. Goal**
Decide **if and when** online access is needed. Nothing in this stage is built in Phase 1.

**2. Files**
```
docs/PHASE2_DESIGN.md      (design only, no code)
```

**3. Content**
Before any online or sync work, `PHASE2_DESIGN.md` must define all of the following:
- **Why online is needed** (for example, multi-device access from other locations).
- **Hosting:** paid hosting with automatic backups for any real business data. Free tiers sleep when idle and have no guaranteed backups, so use them for testing only.
- **Database:** PostgreSQL is considered only here, not in Phase 1.
- **Transaction IDs:** every `StockMovement` gets a globally unique ID (UUID) created at the moment of entry.
- **Conflict resolution:** which rule applies when the same batch is changed in two places.
- **Duplicate prevention:** how a movement received twice is detected and ignored.
- **Stock reconciliation:** how to compare totals and find differences between local and online data.
- **Rollback and backup plan** if sync fails.

**4. Commands**
None.

**5. Check the result**
The Owner has read and approved the design document.

**6. Before moving on**
Only when all items above are written and approved may Phase 2 tickets be created.

---

## Appendix A — Common Problems

| Problem | Fix |
|---|---|
| `python` opens the Microsoft Store | Use `py`, or disable the app execution alias (Stage 0). |
| PowerShell blocks activation | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again. |
| `(.venv)` missing in prompt | Run `.\.venv\Scripts\Activate.ps1` from the `medstock` folder. |
| `startapp` says the folder exists or does not exist | `src\inventory` must exist and be empty before `startapp inventory src\inventory`. |
| `no such table` | Run `python src\manage.py migrate`. |
| Tests cannot import `inventory` | Run `pytest` from the project root, and check `tests/__init__.py` and that `pytest.ini` contains `pythonpath = src`. |
| `manage.py` not found | Use `python src\manage.py ...` from the project root. |
| Wrong "today" near midnight | Use the local date (`Asia/Karachi`), not UTC. |
| AI rewrites too many files | Re-paste `AI_RULES.md` and ask for only the named file. |

## Appendix B — Prompt Checklist for Free AI Chats

Every time, include: (1) `AI_RULES.md`, (2) the ticket file, (3) only the files the AI needs to see, (4) the sentence "Provide complete files, labelled with paths, and do not change anything else."

## Appendix C — Open Questions to Settle With the Owner (from PRD section 9)

1. What records does the drug licence or regulator require for controlled drugs?
2. Should the 90-day near-expiry window become configurable later?
3. Is a supplier history per product needed after v1?
4. May Staff type purchase price on the Receive form, or must the Owner enter it?


---

# Phase 2

Requirements are in `docs/PRD.md` section 10. Tickets are in `docs/tickets/`. The stages above are Phase 1 and are complete. Ticket numbers here are the files in `docs/tickets/`, not the older numbers used in the stages above. Ticket 23 adds Wi-Fi and remote access; online hosting and sync stay deferred as in Stage 16.

### Layout
```
src/config/      settings and URLs
src/inventory/   products, batches, stock movements
src/sales/       [from ticket 10] customers, invoices, returns, accounts
src/purchasing/  [from ticket 10] purchase bills, supplier accounts
src/reports/     [from ticket 10] read-only reports
src/expenses/    [from ticket 21] expenses
src/templates/  src/static/
tests/  docs/  scripts/  ai/  data/
```
`.env.local` and `db.sqlite3` stay in the project root. Run all commands from there. Each app keeps pure rules in its own `logic.py`. Keep files under about 200 lines.

### Order of work
| # | Ticket | Result | Depends on |
|---|---|---|---|
| 01–09 | Phase 1 | Done: stock, FEFO, alerts, roles, CSV | |
| 10 | Foundation | Safe multi-user SQLite, safe backup, new apps | 09 |
| 11 | Modern UI | New layout and shared components | 10 |
| 12 | Pricing and cost | Trade price, schemes, true batch cost | 11 |
| 13 | Customers and accounts | Customers, areas, salesmen, balances | 11 |
| 14 | Draft invoices | Multi-item invoice entry | 12, 13 |
| 15 | Post invoices | FEFO, stock out, numbering, account entries | 14 |
| 16 | A4 print | Printed invoice and PDF | 15 |
| 17 | Payments and credit | Receipts, statements, limits, ageing | 15 |
| 18 | Cancel and returns | Corrections without deleting | 15, 17 |
| 19 | Purchases | Supplier bills, payables | 12 |
| 20 | Core reports | Stock value, sales, profit, dashboard | 18, 19 |
| 21 | Profit and loss | Expenses, monthly and yearly P&L | 20 |
| 22 | More reports | Analysis, expiry, reorder, recall | 20 |
| 23 | Shop setup | Wi-Fi, auto-start, daily backup, remote | 20 |
| 24 | Go-live | Full checks, fresh database, real data | all |

After ticket 17 you already have a usable sales system. Show it to the owner then, before building more.

### The loop for every ticket
```
git switch main
git switch -c ticket-NN-name
# new chat: paste AI_RULES.md, the PRD sections named in the ticket, the ticket,
# and only the files listed under "Show the AI"
python src\manage.py makemigrations
python src\manage.py migrate
pytest -v
findstr /s "django" src\*logic.py        # must print nothing
python src\manage.py runserver           # do the manual check
# mark the ticket Done in docs\tickets\README.md
git status
git add src tests scripts docs requirements.txt AI_RULES.md
git commit -m "..."
git switch main
git merge ticket-NN-name
git push
```
Run `python scripts\backup.py` (from ticket 10) before any `migrate`.

### Rules that keep it safe
1. Write the pure logic and its tests first.
2. Every operation that touches stock or money runs in one `transaction.atomic()`.
3. Never delete or weaken an old test to make it pass. Change one only where the ticket says so.
4. Every new page needs a login test, and a 403 test if Owner only.
5. Staff pages must never contain cost or profit figures.
