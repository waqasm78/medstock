# Ticket 24: Verification and Go-live
PRD: all. Branch: `ticket-24-go-live`

## Steps
1. `tests/test_phase2_reconciliation.py`: after a mixed run of buying, selling, returning, cancelling and paying:
   - batch stock = sum of movements, never below 0
   - each posted line's allocations = paid + bonus
   - customer balance = credit invoices − payments − returns + adjustments
   - supplier balance = bills − payments − returns + adjustments
   - stock value + cost of goods sold + write-offs and returns = purchases + adjustments (within 1 rupee)
2. Extend `verify_backup.py` to report invoice, customer and entry counts.
3. Sweep: every page requires login, Owner pages give Staff 403, no cost on Staff pages.
4. Update README and the security, acceptance and go-live checklists.
5. Fresh start: back up the test database, move it aside, `migrate`, `createsuperuser`, settings, then import products, customers and opening stock, and enter supplier opening balances.
6. Count the shelves against the app. Run alongside paper records for two weeks.

## Done when
- [ ] All tests pass; `check` and `makemigrations --check` are clean.
- [ ] Every PRD rule has a test or a dated manual check.
- [ ] Tax and FBR position confirmed in writing before real tax invoices are issued.
- [ ] Owner signs off.
