# Ticket 13: Customers, Salesmen, Areas and Customer Accounts
PRD: 10.2, 10.3. Branch: `ticket-13-customers`

## Show the AI
`inventory/models.py` (for `LedgerQuerySet`), `permissions.py`, `base.html`, supplier list and form templates

## Steps
1. Models in `sales`: `Area`, `Salesman`, `Customer`, `ShopSettings` (one row), `CustomerEntry`.
2. `CustomerEntry` is append-only, blocked the same way as `StockMovement` (save, delete, bulk update and bulk delete). Read-only in admin.
3. Data migration: create the "Cash Sale" customer and the settings row.
4. Pages: customer list (search by name, area, phone; shows balance), add, edit, areas, salesmen, Settings (Owner).
5. Owner only: credit limit, default discount, opening balance (creates an OPENING entry, once per customer).
6. CSV import for customers with opening balance (Owner). All rows or none.

## Done when
- [ ] Balance equals the sum of entries. Entries cannot be edited or deleted.
- [ ] Name is required; a second opening balance is refused.
- [ ] Staff cannot set credit limit, discount or opening balance, even by POST.
- [ ] Cash Sale cannot be renamed or deactivated.

## Tests
`test_customers.py`: the above, plus login and 403 checks.
