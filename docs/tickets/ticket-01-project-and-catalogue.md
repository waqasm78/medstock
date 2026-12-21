# Ticket 01 — Django Setup, Login, SQLite and Product Catalogue

**Filename:** `docs/tickets/ticket-01-project-and-catalogue.md`
**Depends on:** Nothing (assumes tools, repo, `AI_RULES.md`, `.gitignore`, `docs/PRD.md` and `docs/IMPLEMENTATION_PLAN.md` already exist and are committed)
**PRD sections:** 1.3 (login rule), 2.1, 3.7, 3.8, 4 (dashboard shell)

## Purpose
Create the empty Django project, make every page require login, and let a logged-in user add, edit, list and search products. Product validation lives in pure Python (`validate_product()`) and is tested before any web page uses it.

## Project layout (applies to every ticket)
All application code lives in `src/`. Tests, docs, scripts, `pytest.ini`, `.env.local` and `db.sqlite3` stay in the project root. **Run every command from the project root**, using `python src\manage.py ...`.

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

## Files to create or edit
```
requirements.txt                     (edit if needed; project root)
pytest.ini                           (create; project root; sets pythonpath = src)
.env.local                           (create in project root, NEVER committed)
src/manage.py                        (created by Django)
src/config/settings.py                   (edit)
src/config/urls.py                       (edit)
src/inventory/__init__.py                (created by Django)
src/inventory/logic.py                   (create; NO Django imports)
src/inventory/models.py                  (Product only)
src/inventory/admin.py
src/inventory/forms.py                   (create)
src/inventory/views.py
src/inventory/urls.py                    (create)
src/templates/base.html
src/templates/registration/login.html
src/templates/inventory/dashboard.html
src/templates/inventory/product_list.html
src/templates/inventory/product_form.html
src/static/css/style.css                 (minimal for now)
tests/__init__.py                    (empty)
tests/test_logic.py                  (create)
tests/test_access.py                 (create)
tests/test_products.py               (create)
```

## Step-by-step
1. Create a branch and install Phase 1 packages only (`django>=5.0,<6.0`, `python-dotenv`, `pytest`, `pytest-django`). Do not add PostgreSQL, gunicorn or whitenoise yet.
2. Create the `src/` folder, then the Django project and app inside it (see commands). If `src/inventory/` already exists, delete the empty folder first.
3. Generate a secret key and put it in `.env.local` **in the project root** (not inside `src/`) with `DEBUG=True` and `ALLOWED_HOSTS=localhost,127.0.0.1`.
4. Create `pytest.ini` in the project root (`DJANGO_SETTINGS_MODULE = config.settings`, `pythonpath = src`, `python_files = test_*.py`, `testpaths = tests`) and an empty `tests/__init__.py`. `pythonpath = src` is what lets tests write `from inventory.logic import ...`.
5. Edit `src/config/settings.py`: `BASE_DIR` is now `src/`, so also define `PROJECT_ROOT = BASE_DIR.parent`; load `PROJECT_ROOT / ".env.local"` with python-dotenv; SQLite file `PROJECT_ROOT / "db.sqlite3"` only (the database stays in the project root so backup steps are unchanged); add `inventory` to `INSTALLED_APPS`; `LOGIN_URL = 'login'`, `LOGIN_REDIRECT_URL = 'dashboard'`, `LOGOUT_REDIRECT_URL = 'login'`; `TIME_ZONE = 'Asia/Karachi'`, `USE_TZ = True`; `src/templates/` and `src/static/` directories configured.
6. **Write the logic first.** In `src/inventory/logic.py` add `validate_product(name, reorder_level) -> list[str]`:
   - blank or spaces-only name → `Name is required`
   - reorder level must be a whole number 0 or more (reject -1, 2.5, text, blank); suggested message (not in PRD 3.8): `Reorder level must be a whole number of 0 or more`
7. Write `tests/test_logic.py` and run `pytest -v` until green.
8. Add the `Product` model (all PRD 2.1 fields; `reorder_level` default 0; `is_controlled` default False; `is_active` default True). No delete button anywhere. Register in admin. Run migrations and create a superuser.
9. Build `forms.py`, views and templates: dashboard (shows **total products only** for now), product list with search (brand name or generic name, case-insensitive), product add and edit. Forms call `validate_product()` and show its messages without rewording. Every view is login-protected.
10. `base.html` has navigation (Dashboard, Products) and a logout **button** (POST form).
11. Write `tests/test_access.py` and `tests/test_products.py`. Run all tests, check manually, commit.

**AI prompt (paste `AI_RULES.md` first):** "Implement Ticket 01 from the attached ticket file. Provide complete files, labelled with paths, and do not change anything else. `src/inventory/logic.py` must have no Django imports."

## Commands
```
git switch -c ticket-01-catalogue
pip install -r requirements.txt
mkdir src
mkdir src\inventory
django-admin startproject config src
python src\manage.py startapp inventory src\inventory
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
python src\manage.py check
pytest -v
python src\manage.py makemigrations
python src\manage.py migrate
python src\manage.py createsuperuser
python src\manage.py runserver
findstr "django" src\inventory\logic.py
git status
git add src tests pytest.ini requirements.txt
git commit -m "feat: Django setup, login, product catalogue, validate_product"
git switch main
git merge ticket-01-catalogue
git push
```
(`findstr` must print nothing. `git status` must not list `.env.local`, `.venv` or `db.sqlite3`. If your project was created earlier with the old flat layout, run `MOVE_TO_SRC.ps1` instead of the `startproject` steps.)

## Acceptance criteria
- [ ] `python src\manage.py check` reports no issues.
- [ ] `manage.py`, `config/`, `inventory/`, `templates/` and `static/` are inside `src/`; `.env.local` and `db.sqlite3` are in the project root.
- [ ] `pytest -v` run from the project root finds and passes the tests.
- [ ] Visiting `/`, `/products/` or any product URL while logged out redirects to the login page.
- [ ] After login you land on the dashboard showing the total product count.
- [ ] Adding a product with an empty name shows exactly `Name is required`; nothing is saved.
- [ ] Reorder level `-1`, `2.5` and `abc` are rejected; `0` and `25` are accepted.
- [ ] Search finds a product by brand name and by generic name.
- [ ] Editing a product keeps its data; there is no way to delete a product in the app.
- [ ] `src/inventory/logic.py` contains no Django import.

## Tests to write
`tests/test_logic.py` (pure, no database):
- empty name, spaces-only name → `Name is required`
- valid name + reorder 0 → no errors
- reorder -1, 2.5, "abc", "" → error list is not empty
- name empty AND reorder -1 → both errors returned

`tests/test_access.py`:
- anonymous GET to dashboard, product list, product add, product edit → 302 to login

`tests/test_products.py` (with `@pytest.mark.django_db`):
- POST valid product creates one row
- POST empty name creates nothing and response contains `Name is required`
- search by brand and by generic name returns the right product only
- inactive product still appears in the product list

## Out of scope
Suppliers, batches, stock movements, roles beyond login, alerts, CSS polish.
