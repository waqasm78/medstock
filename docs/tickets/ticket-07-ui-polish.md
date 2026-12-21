# Ticket 07 — Clean, Phone-Friendly UI Polish

**Filename:** `docs/tickets/ticket-07-ui-polish.md`
**Depends on:** Tickets 01–06 merged
**PRD sections:** 6 (phone-friendly, simple, no JS framework), 4

## Purpose
Make every screen readable on a phone with plain CSS: clear status badges, tables that scroll sideways, and large Receive and Issue buttons. No behaviour changes.

## Files to create or edit
```
src/static/css/style.css
src/templates/base.html                      (viewport meta tag, nav layout)
src/templates/inventory/*.html               (table wrappers, badge classes, button classes)
src/templates/inventory/_status_badge.html   (create: small reusable badge snippet)
src/inventory/templatetags/__init__.py       (optional)
src/inventory/templatetags/stock_extras.py   (optional: badge helper; may import Django)
screenshots/                             (your own before/after images)
tests/test_ui_markup.py                  (create)
```

## Step-by-step
1. Branch from `main`. Take "before" screenshots at phone width.
2. `base.html`: add `<meta name="viewport" content="width=device-width, initial-scale=1">`.
3. `style.css` (plain CSS only; no CDN, no JavaScript framework, no external fonts, so it works offline):
   - background `#f8fafc`, dark slate text (for example `#1e293b`), one teal accent `#0f766e`.
   - minimum 16 px body text; form fields full width with a 44 px minimum height.
   - `.table-wrap { overflow-x: auto; }` around every table.
   - `.btn-primary` and `.btn-large` (at least 56 px tall, full width on phones) for **Receive Stock** and **Issue Stock**.
4. Badges (always text plus colour, never colour alone):
   - `Expired` red, `Near expiry` amber, `Out of stock` grey.
   - Apply them on product list, alert pages and batch views using the existing logic functions, not new rules.
5. Wrap every table in `.table-wrap`. Put large Receive and Issue buttons on the dashboard.
6. Check at phone width in the browser (F12 → device toolbar). Optional: test on a real phone on trusted Wi-Fi with `python src\manage.py runserver 0.0.0.0:8000` and your PC's IP in `ALLOWED_HOSTS`; turn it off afterwards.
7. Run all tests, take "after" screenshots, commit.

**AI prompt:** "Implement Ticket 07: CSS and template markup only. Do not change views, models or logic. Provide complete files labelled with paths and change nothing else."

## Commands
```
git switch -c ticket-07-ui
pytest -v
python src\manage.py runserver
git status
git add src screenshots tests
git commit -m "style: phone-friendly layout and status badges"
git switch main
git merge ticket-07-ui
git push
```

## Acceptance criteria
- [ ] At 375 px width nothing is cut off; wide tables scroll sideways inside their own box, the page body does not.
- [ ] Expired, Near expiry and Out of stock each show a distinct badge **with text**.
- [ ] Receive Stock and Issue Stock buttons are large and reachable from the dashboard.
- [ ] Colours match the direction above (`#f8fafc`, slate text, `#0f766e` accent).
- [ ] The page loads with no internet (no external CSS, fonts, scripts).
- [ ] All earlier tests still pass; no view, model or logic file changed.

## Tests to write
`tests/test_ui_markup.py`: dashboard HTML contains the viewport meta tag; alert pages wrap tables in `table-wrap`; expired page contains the text `Expired`; near-expiry page contains `Near expiry`; no template contains `http://` or `https://` asset links (scan `src/templates/` for `<link`/`<script src=`); Staff page output still has no purchase price.

## Out of scope
JavaScript, dark mode, logos, barcode scanning, new features.
