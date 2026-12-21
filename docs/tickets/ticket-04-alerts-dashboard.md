# Ticket 04 — Alerts Pages and Dashboard Counts

**Filename:** `docs/tickets/ticket-04-alerts-dashboard.md`
**Depends on:** Tickets 01–03 merged
**PRD sections:** 3.1, 4, 7 (dashboard counts match alert pages)

## Purpose
Show Low Stock, Near Expiry and Expired pages and four dashboard counts. One shared helper feeds both the dashboard and the pages, so the numbers can never disagree.

## Files to create or edit
```
src/inventory/logic.py          (add is_near_expiry, available_quantity, is_low_stock)
src/inventory/services.py       (add alert_data(today))
src/inventory/views.py
src/inventory/urls.py
src/templates/base.html         (add Alerts menu)
src/templates/inventory/dashboard.html   (edit: four counts as links)
src/templates/inventory/alerts_low_stock.html
src/templates/inventory/alerts_near_expiry.html
src/templates/inventory/alerts_expired.html
tests/test_logic.py         (add)
tests/test_alerts.py        (create)
```

## Step-by-step
1. Branch from `main`.
2. **Logic first** (standard library only; `today` is a parameter):
   - `is_near_expiry(expiry_date, today, window_days=90)` → not expired AND `expiry_date <= today + 90 days`. Today and day 90 are near; day 91 is not; yesterday is expired, not near.
   - `available_quantity(batches, today)` → sum of `quantity` over **non-expired** batches.
   - `is_low_stock(available, reorder_level)` → `available <= reorder_level`.
3. `services.alert_data(today)` returns one structure with: `low_stock_products`, `near_expiry_batches`, `expired_batches`, and `total_products`. It uses only the logic functions above and movement sums.
   - Low stock: **active** products only.
   - Near Expiry and Expired: only batches whose stock on hand is greater than 0.
4. URLs: `/alerts/low-stock/`, `/alerts/near-expiry/`, `/alerts/expired/`.
5. Dashboard shows four counts (total products, low-stock products, near-expiry batches, expired batches); each count links to its page. The dashboard view and the three pages **must call `alert_data()`**.
6. Do **not** show purchase price or valuation on any alert page.
7. Tests, manual check, commit.

**AI prompt:** "Implement Ticket 04 using the pure functions in `src/inventory/logic.py`. Provide complete files labelled with paths and change nothing else."

## Commands
```
git switch -c ticket-04-alerts
pytest -v
python src\manage.py runserver
findstr "django" src\inventory\logic.py
git status
git add src tests
git commit -m "feat: alerts pages and dashboard counts"
git switch main
git merge ticket-04-alerts
git push
```

## Acceptance criteria
- [ ] A batch expiring today appears under Near Expiry (usable), not Expired.
- [ ] A batch expiring today+90 is Near Expiry; today+91 is on no alert page.
- [ ] A batch expiring yesterday with stock appears under Expired only.
- [ ] A batch (any date) with zero stock appears on neither Near Expiry nor Expired.
- [ ] Expired stock is excluded from a product's available quantity, so it can trigger Low Stock.
- [ ] Low Stock lists a product when available equals reorder level and when it is below; not when above.
- [ ] Inactive products never appear on Low Stock.
- [ ] Each dashboard number equals the number of rows on the matching page, and each is a working link.
- [ ] Anonymous users are redirected to login on all three pages.
- [ ] No purchase price appears on these pages.

## Tests to write
`tests/test_logic.py` additions (pure): near-expiry at day 0, 89, 90, 91, and −1; `available_quantity` ignores expired batches and includes expiry-today; `is_low_stock` equal/below/above; empty batch list gives 0.

`tests/test_alerts.py`: fixture with batches at −1, 0, +90, +91 days and one zero-stock batch; each lands on the right page; dashboard counts equal list lengths; inactive product excluded from Low Stock; anonymous redirect.

## Note for the owner
Per PRD 3.1 a product with reorder level 0 and no stock counts as Low Stock (0 ≤ 0). Keep this behaviour (PRD wins) and mention it to the owner when training staff.

## Out of scope
Email/SMS notifications, configurable 90-day window (PRD open question 2).
