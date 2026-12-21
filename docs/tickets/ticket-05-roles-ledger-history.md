# Ticket 05 — Owner/Staff Roles, Adjustments, Write-offs, Returns and Movement History

**Filename:** `docs/tickets/ticket-05-roles-ledger-history.md`
**Depends on:** Tickets 01–04 merged
**PRD sections:** 1.3, 2.4, 3.4, 3.5, 3.6, 3.8, 5 (screens 8 and 9), 7

## Purpose
Enforce Owner vs Staff **in server code** (HTTP 403), add the Owner-only stock corrections, hide purchase prices from Staff, and show a chronological movement history.

## Files to create or edit
```
src/inventory/logic.py          (add validate_reason, validate_adjustment, validate_removal, validate_non_negative_result)
src/inventory/permissions.py    (extend: owner_required decorator)
src/inventory/migrations/000X_create_owner_group.py   (data migration)
src/inventory/services.py       (add adjust_stock, write_off_stock, return_to_supplier)
src/inventory/forms.py
src/inventory/views.py
src/inventory/urls.py
src/templates/base.html         (Owner-only links shown only to Owners)
src/templates/403.html
src/templates/inventory/adjust.html
src/templates/inventory/write_off.html
src/templates/inventory/return_to_supplier.html
src/templates/inventory/movement_history.html
src/templates/inventory/batch_detail.html   (purchase price only for Owner)
tests/test_logic.py         (add)
tests/test_permissions.py   (create)
tests/test_owner_actions.py (create)
```

## Step-by-step
1. Branch from `main`.
2. **Logic first** (standard library only):
   - `validate_reason(reason)` → blank/spaces → `Reason is required`.
   - `validate_non_negative_result(current_stock, change)` → error `Stock cannot go below zero` (suggested wording, not in PRD 3.8) when `current_stock + change < 0`.
   - `validate_adjustment(change, reason, current_stock)`: change must be a non-zero whole number (suggested message `Adjustment must be a non-zero whole number`), reason required, result not negative.
   - `validate_removal(quantity, current_stock, reason=None, reason_required=False)` for write-off (reason required) and return (reason not required): quantity whole number 1+ using the exact quantity message; cannot exceed stock on hand.
3. `permissions.py`: keep `is_owner(user)` (Owner group or superuser). Add `owner_required` decorator: anonymous → redirect to login; logged-in non-Owner → **HTTP 403** using `src/templates/403.html` (never a redirect).
4. Data migration creates the `Owner` group. Create each Staff user in admin with **no** superuser flag and **no** Owner group.
5. Services (each in `transaction.atomic()`, each creates exactly one movement with `created_by`):
   - `adjust_stock` → `ADJUSTMENT` (+ or −), reason required.
   - `write_off_stock` → `WRITE_OFF` (−), reason required, works on expired batches (and any batch with stock).
   - `return_to_supplier` → `RETURN_TO_SUPPLIER` (−), reference recommended (not required).
6. Views `/adjust/`, `/write-off/`, `/return-to-supplier/` use `@owner_required`. Hiding nav links is convenience only; the decorator is the protection.
7. Purchase price: shown only to Owners (batch detail, later CSV). For Staff, the view must not pass the field to the template and the template must not render it. The Receive form still lets Staff **type** purchase price (required field); confirm this with the owner (open question 4).
8. Movement history `/history/`: newest or oldest first (pick one, say which on the page), filter by product and batch, columns: time, product, batch, type, quantity, reference, reason, user. Visible to Staff and Owner.
9. Tests, manual check, commit.

**AI prompt:** "Implement Ticket 05. Owner-only pages must return HTTP 403 for Staff, enforced in the view layer. Staff must never receive purchase price in the template context. Provide complete files labelled with paths and change nothing else."

## Commands
```
git switch -c ticket-05-roles
python src\manage.py makemigrations --check
python src\manage.py migrate
pytest -v
python src\manage.py runserver
findstr "django" src\inventory\logic.py
git status
git add src tests
git commit -m "feat: roles, adjustments, write-offs, returns, history"
git switch main
git merge ticket-05-roles
git push
```

## Acceptance criteria
- [ ] Anonymous user → redirect to login on **every** page.
- [ ] Staff → HTTP 403 on `/adjust/`, `/write-off/`, `/return-to-supplier/` (and later CSV and valuation pages).
- [ ] Owner and superuser can use all of them.
- [ ] Staff users in the test database are not superusers and not in the Owner group.
- [ ] Adjustment or write-off with blank reason → `Reason is required`; nothing saved.
- [ ] Adjustment of −999 on a batch with 5 units is rejected; stock stays 5.
- [ ] Write-off or return larger than stock on hand is rejected.
- [ ] Writing off an expired batch creates a negative `WRITE_OFF` row; the batch leaves the Expired page.
- [ ] Staff cannot issue controlled products; Owner can (Ticket 03 rule still passes).
- [ ] Purchase price text/number does not appear anywhere in a Staff user's page output.
- [ ] History shows every movement with user and time and filters by product and batch.

## Tests to write
`tests/test_logic.py` additions (pure): `Reason is required` for "", "   "; non-negative-result boundaries (exactly zero allowed, −1 below zero rejected); adjustment zero rejected; removal bigger than stock rejected.

`tests/test_permissions.py`: parametrised anonymous → 302 login for all URLs; parametrised Staff → 403 for Owner URLs; Owner → 200; superuser → 200; Staff page HTML does not contain the known purchase price string (e.g. `123.45`).

`tests/test_owner_actions.py`: adjust up and down; adjust below zero rejected; write-off expired batch; return to supplier; missing reason rejected; each creates exactly one movement with correct type, sign and user; rollback on failure; history filters.

## Out of scope
CSV (Ticket 06), user-management screens beyond Django admin, controlled-drug register (open question 1).
