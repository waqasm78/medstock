# Ticket 03 — Issue Stock with FEFO

**Filename:** `docs/tickets/ticket-03-issue-fefo.md`
**Depends on:** Ticket 02 merged
**PRD sections:** 1.3 (controlled rule), 3.1, 3.3, 3.4 (expired never issued), 3.8

## Purpose
Issue stock First-Expiry-First-Out across **non-expired** batches, all or nothing, using pure `allocate_fefo()` and `validate_issue()`.

## Files to create or edit
```
src/inventory/logic.py          (add is_expired, allocate_fefo, validate_issue)
src/inventory/permissions.py    (create: is_owner(user) only)
src/inventory/services.py       (add product_batches_with_stock(), issue_stock())
src/inventory/forms.py          (issue form)
src/inventory/views.py
src/inventory/urls.py
src/templates/base.html         (add Issue link)
src/templates/inventory/issue.html
tests/test_logic.py         (add)
tests/test_issue.py         (create)
```

## Step-by-step
1. Branch from `main`.
2. **Logic first** (standard library only):
   - `is_expired(expiry_date, today)` → `expiry_date < today` (expiry today is usable).
   - `allocate_fefo(batches, quantity, today)`: each batch is a dict with `id`, `expiry_date`, `quantity` (stock on hand), `created_at`. Skip expired and zero-stock batches; sort by `expiry_date` then `created_at`; take from each batch until done; return a list of `(batch_id, qty_taken)`; raise `ValueError("Not enough stock")` when total non-expired stock is short. Never changes its input.
   - `validate_issue(quantity, is_controlled, is_owner) -> list[str]`: quantity not a whole number of 1 or more → `Quantity must be a whole number of 1 or more`; `is_controlled and not is_owner` → `Only the Owner can issue controlled products` (suggested wording; not in PRD 3.8).
3. `permissions.py`: `is_owner(user)` is true for superusers or members of the group `Owner`. Create the `Owner` group in admin (Ticket 05 makes it permanent with a data migration).
4. `services.py`:
   - `product_batches_with_stock(product)` → list of batch dicts, where `quantity` = sum of movements (batches with 0 stock may be included or left out).
   - `issue_stock(user, product, quantity, reference, today)` in `transaction.atomic()`: run `validate_issue()`, build the batch list, call `allocate_fefo()`, create **one negative `ISSUE` movement per batch used** with `created_by=user`. If `ValueError` is raised, show `Not enough stock` and create nothing.
5. Issue view and form: active products only, quantity, optional reference (bill number). Large Issue button comes in Ticket 07.
6. Tests, manual check, commit.

**AI prompt:** "Implement Ticket 03. Views must call `allocate_fefo()`; do not re-implement FEFO. Provide complete files labelled with paths and change nothing else."

## Commands
```
git switch -c ticket-03-issue
pytest -v
python src\manage.py runserver
findstr "django" src\inventory\logic.py
git status
git add src tests
git commit -m "feat: FEFO issue stock"
git switch main
git merge ticket-03-issue
git push
```

## Acceptance criteria
- [ ] PRD worked example: batches expiring Mar (5), Jan (3), Feb (4); issue 6 → ISSUE −3 on Jan batch, ISSUE −3 on Feb batch, March untouched.
- [ ] Two batches with the same expiry: the one created earlier is used first.
- [ ] A batch with expiry yesterday and stock is never allocated; expiry today is allocated.
- [ ] Issuing more than the non-expired total → exactly `Not enough stock`, and the movement count does not change.
- [ ] Exactly enough stock succeeds and leaves stock 0.
- [ ] Quantity 0, -1, 2.5, blank → `Quantity must be a whole number of 1 or more`.
- [ ] Staff cannot issue a controlled product; Owner can.
- [ ] If any step fails, no ISSUE movements remain (all-or-nothing).
- [ ] Every ISSUE row records the logged-in user and the reference.

## Tests to write
`tests/test_logic.py` additions (pure): PRD example; same-expiry tie-break by `created_at`; expired skipped; zero-stock skipped; insufficient raises `ValueError("Not enough stock")` with the exact text; exact-fit; one-unit boundary (total−1 and total+1); input list not modified; `is_expired` today/yesterday; `validate_issue` messages and controlled/owner combinations.

`tests/test_issue.py` (database): PRD example through the view; expired batch (create via `Batch` + movement in the test, since the Receive form rejects past expiry) is ignored; insufficient stock creates zero movements; rollback test; Staff blocked on controlled product; Owner allowed; anonymous redirected.

## Out of scope
Alerts, adjustments, write-offs, role decorators and 403 pages (Ticket 05).
