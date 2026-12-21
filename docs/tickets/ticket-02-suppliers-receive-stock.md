# Ticket 02 — Suppliers and Receive Stock (Immutable RECEIPT Movements)

**Filename:** `docs/tickets/ticket-02-suppliers-receive-stock.md`
**Depends on:** Ticket 01 merged
**PRD sections:** 2.2, 2.3, 2.4 (ledger principle), 3.2, 3.8

## Layout reminder
All code is under `src/` (see Ticket 01 "Project layout"). Run commands from the project root. Tests stay in `tests/`.

## Purpose
Add suppliers, batches and the immutable stock ledger, then let any logged-in user receive stock. Stock enters the system **only** through a validated, all-or-nothing receipt that creates a `RECEIPT` movement.

## Files to create or edit
```
src/inventory/logic.py          (add to_whole_number, validate_receipt)
src/inventory/models.py         (add Supplier, Batch, StockMovement + ledger manager)
src/inventory/admin.py          (StockMovement fully read-only)
src/inventory/services.py       (create: receive_stock(), batch_stock(), ReceiptError)
src/inventory/forms.py          (supplier form, receive form)
src/inventory/views.py
src/inventory/urls.py
src/templates/base.html         (add Suppliers, Receive links)
src/templates/inventory/supplier_list.html
src/templates/inventory/supplier_form.html
src/templates/inventory/receive.html
tests/test_logic.py         (add receipt tests)
tests/test_models.py        (create: ledger tests)
tests/test_receive.py       (create)
```

## Step-by-step
1. Branch from `main`.
2. **Logic first.** Add `validate_receipt(batch_number, expiry_date, quantity, today, existing_expiry=None) -> list[str]` to `logic.py` (standard library only):
   - blank/spaces batch number → `Batch number is required`
   - quantity missing, zero, negative, text or decimal (2.5) → `Quantity must be a whole number of 1 or more`
   - expiry `<= today` → `Expiry date must be in the future`. A **missing** expiry also uses this message (assumption; confirm with the owner).
   - `existing_expiry` given and different from `expiry_date` → `Expiry date does not match this batch`
   - `today` is always a parameter; the function never reads the clock.
   - Add the helper `to_whole_number(value)` (int or digit text → int, otherwise `None`) and use it for the quantity check.
3. Add models:
   - `Supplier` (name required, phone, notes).
   - `Batch` (product, batch_number, expiry_date, purchase_price, mrp, supplier optional, created_at auto). `unique_together (product, batch_number)`. Money = `DecimalField(max_digits=10, decimal_places=2)`. Foreign keys use `on_delete=PROTECT`.
   - `StockMovement` (batch, type with the five PRD choices, signed integer `quantity` that can never be 0, reference, reason, note, created_by, created_at auto).
4. **Make the ledger immutable:** `save()` raises an error if the row already has a primary key; `delete()` always raises; a custom manager/queryset makes `update()`, `delete()` and `bulk_update()` raise. Admin: no add, change or delete permission for movements.
5. In `services.py`:
   - `batch_stock(batch)` = sum of that batch's movement quantities (0 if none).
   - `receive_stock(user, product, batch_number, expiry_date, quantity, purchase_price, mrp, supplier, reference, today)` runs inside `transaction.atomic()`: look up existing batch → call `validate_receipt()` with its expiry → create batch if needed → create `RECEIPT` movement (+quantity, `created_by=user`). Any failure leaves **no** batch and **no** movement.
6. Views: supplier list/add (name required), Receive form (active products only; supplier optional; fields per PRD). "Today" is `timezone.localdate()`. Show validation messages exactly as returned.
7. Staff may use the Receive form. Staff will type purchase price here (it is required) but must never see it again; this is enforced in Ticket 05. Do not display purchase price on any list in this ticket.
8. Forms: `batch_number`, `expiry_date` and `quantity` are **not** marked required in the Django form, so blank values reach `validate_receipt()` and show the exact PRD messages. Inactive products are filtered out of the product dropdown.
9. If the batch already exists, its original purchase price and MRP are kept; only a new RECEIPT movement is added.
10. Migrate (creates `0002_...`; commit the migration file), test, manual check, commit.

**AI prompt:** "Implement Ticket 02. Use `validate_receipt()` from `src/inventory/logic.py` and do not copy its rules into views. Provide complete files labelled with paths and change nothing else."

## Commands
```
git switch -c ticket-02-receive
python src\manage.py makemigrations
python src\manage.py migrate
pytest -v
python src\manage.py runserver
findstr "django" src\inventory\logic.py
git status
git add src tests
git commit -m "feat: suppliers, batches, immutable ledger, receive stock"
git switch main
git merge ticket-02-receive
git push
```

## Acceptance criteria
- [ ] Receiving 10 units of batch `A1` with expiry six months ahead creates 1 batch and 1 movement of +10 with the right `created_by`.
- [ ] Receiving 5 more of `A1` with the **same** expiry adds a second movement and **no** new batch; stock = 15.
- [ ] Different expiry for `A1` → `Expiry date does not match this batch`.
- [ ] Expiry yesterday or today → `Expiry date must be in the future`.
- [ ] Quantity `0`, `-3`, `2.5`, blank → `Quantity must be a whole number of 1 or more`.
- [ ] Blank batch number → `Batch number is required`.
- [ ] Every rejected receipt leaves the database unchanged (zero new batches, zero new movements).
- [ ] Editing or deleting a movement (object or bulk queryset) raises an error; admin offers no edit/delete.
- [ ] Duplicate (product, batch_number) cannot be created.
- [ ] Inactive products are not offered on the Receive form.

## Tests to write
`tests/test_logic.py` additions (pure): each message above; valid receipt → no errors; expiry = today rejected; expiry = tomorrow accepted; matching and mismatching `existing_expiry`; multiple errors returned together.

`tests/test_models.py`: movement edit raises; movement delete raises; `queryset.update()` raises; `queryset.delete()` raises; duplicate (product, batch_number) rejected; zero quantity rejected.

`tests/test_receive.py`: success creates exactly one batch and one movement; second receipt adds movement only; mismatch rejected with zero new rows; failed receipt rolls back (simulate an error after batch creation and assert no batch remains); anonymous user redirected; inactive product not selectable.

## Out of scope
Issuing, alerts, roles, CSV.
