# Ticket 18: Cancel Invoice and Sales Returns
PRD: 10.8, 3.8, 10.10. Branch: `ticket-18-returns`

## Show the AI
`sales/*.py`, `inventory/models.py`, `tests/test_reconciliation.py`

## Steps
1. Add movement types `SALES_RETURN` and `SALE_CANCEL` (positive only), with a migration.
2. Logic: `validate_return`, `return_credit(line_total, paid_qty, returned_paid)`. The last return takes the remainder so rounding never drifts.
3. Models: `SalesReturn`, `ReturnLine`.
4. `cancel_invoice` and `create_return`, Owner only, each in one transaction. New movements use the original allocation's unit cost.
5. Printable credit note. Refund entry only when money is actually paid back.
6. Update `test_reconciliation.py` so its "all movement types are present" check includes the two new types.

## Done when
- [ ] Cancel restores each batch exactly and the balance returns to its old value.
- [ ] Cancelled invoice keeps its number and cannot be cancelled twice.
- [ ] `Return is more than the quantity sold`, `This invoice has returns and cannot be cancelled` and `Reason is required` appear exactly.
- [ ] Returning everything in parts credits exactly the invoice line total.
- [ ] Staff get 403.

## Tests
`test_returns.py` plus reconciliation across sale, return and cancel.
