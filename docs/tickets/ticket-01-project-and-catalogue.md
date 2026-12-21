# Ticket 01 — Django Setup, Login, SQLite and Product Catalogue

**Filename:** `docs/tickets/ticket-01-project-and-catalogue.md`
**Depends on:** Nothing (assumes tools, repo, `AI_RULES.md`, `.gitignore`, `docs/PRD.md` and `docs/IMPLEMENTATION_PLAN.md` already exist and are committed)
**PRD sections:** 1.3 (login rule), 2.1, 3.7, 3.8, 4 (dashboard shell)

## Purpose
Create the empty Django project, make every page require login, and let a logged-in user add, edit, list and search products. Product validation lives in pure Python (`validate_product()`) and is tested before any web page uses it.

## Files to create or edit
```
requirements.txt                     (edit if needed)
pytest.ini                           (create)
.env.local                           (create, NEVER committed)
config/settings.py                   (edit)
config/urls.py                       (edit)
inventory/__init__.py                (created by Django)
inventory/logic.py                   (create; NO Django imports)
inventory/models.py                  (Product only)
inventory/admin.py
inventory/forms.py                   (create)
inventory/views.py
inventory/urls.py                    (create)
templates/base.html
templates/registration/login.html
templates/inventory/dashboard.html
templates/inventory/product_list.html
templates/inventory/product_form.html
static/css/style.css                 (minimal for now)
tests/__init__.py                    (empty)
tests/test_logic.py                  (create)
tests/test_access.py                 (create)
tests/test_products.py               (create)
```

## Step-by-step
1. Create a branch and install Phase 1 packages only (`django>=5.0,<6.0`, `python-dotenv`, `pytest`, `pytest-django`). Do not add PostgreSQL, gunicorn or whitenoise yet.
2. Create the Django project and app (see commands). If an `inventory/` folder already exists, delete the empty folder first.
3. Generate a secret key and put it in `.env.local` with `DEBUG=True` and `ALLOWED_HOSTS=localhost,127.0.0.1`.
4. Create `pytest.ini` (`DJANGO_SETTINGS_MODULE = config.settings`, `python_files = test_*.py`, `testpaths = tests`) and an empty `tests/__init__.py`.
5. Edit `config/settings.py`: load `.env.local` with python-dotenv; SQLite `db.sqlite3` only; add `inventory` to `INSTALLED_APPS`; `LOGIN_URL = 'login'`, `LOGIN_REDIRECT_URL = 'dashboard'`, `LOGOUT_REDIRECT_URL = 'login'`; `TIME_ZONE = 'Asia/Karachi'`, `USE_TZ = True`; `templates/` and `static/` directories configured.
6. **Write the logic first.** In `inventory/logic.py` add `validate_product(name, reorder_level) -> list[str]`:
   - blank or spaces-only name → `Name is required`
   - reorder level must be a whole number 0 or more (reject -1, 2.5, text, blank); suggested message (not in PRD 3.8): `Reorder level must be a whole number of 0 or more`
7. Write `tests/test_logic.py` and run `pytest -v` until green.
8. Add the `Product` model (all PRD 2.1 fields; `reorder_level` default 0; `is_controlled` default False; `is_active` default True). No delete button anywhere. Register in admin. Run migrations and create a superuser.
9. Build `forms.py`, views and templates: dashboard (shows **total products only** for now), product list with search (brand name or generic name, case-insensitive), product add and edit. Forms call `validate_product()` and show its messages without rewording. Every view is login-protected.
10. `base.html` has navigation (Dashboard, Products) and a logout **button** (POST form).
11. Write `tests/test_access.py` and `tests/test_products.py`. Run all tests, check manually, commit.

**AI prompt (paste `AI_RULES.md` first):** "Implement Ticket 01 from the attached ticket file. Provide complete files, labelled with paths, and do not change anything else. `inventory/logic.py` must have no Django imports."

## Commands
```
git switch -c ticket-01-catalogue
pip install -r requirements.txt
django-admin startproject config .
python manage.py startapp inventory
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
python manage.py check
pytest -v
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
findstr "django" inventory\logic.py
git status
git add config inventory templates static tests manage.py pytest.ini requirements.txt
git commit -m "feat: Django setup, login, product catalogue, validate_product"
git switch main
git merge ticket-01-catalogue
git push
```
(`findstr` must print nothing. `git status` must not list `.env.local`, `.venv` or `db.sqlite3`.)

## Acceptance criteria
- [ ] `python manage.py check` reports no issues.
- [ ] Visiting `/`, `/products/` or any product URL while logged out redirects to the login page.
- [ ] After login you land on the dashboard showing the total product count.
- [ ] Adding a product with an empty name shows exactly `Name is required`; nothing is saved.
- [ ] Reorder level `-1`, `2.5` and `abc` are rejected; `0` and `25` are accepted.
- [ ] Search finds a product by brand name and by generic name.
- [ ] Editing a product keeps its data; there is no way to delete a product in the app.
- [ ] `inventory/logic.py` contains no Django import.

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
