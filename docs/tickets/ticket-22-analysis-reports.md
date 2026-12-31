# Ticket 22: Analysis, Expiry, Reorder and Recall
PRD: 10.11. Branch: `ticket-22-analysis`

## Show the AI
`reports/*.py`, `sales/models.py`, `inventory/models.py`

## Steps
1. Sales by product, customer, salesman and area, sortable, with period filter.
2. Expiry report (30/60/90/180 days) with value; write-off loss by period.
3. Slow and dead stock (no sale in 60/90/180 days).
4. Reorder list: low products, suggested packs = max(reorder level, last 30 days' sales) − available, never below 0. Grouped by last supplier.
5. Batch recall: search a batch number, list customers, phones, invoices and net packs after returns, plus stock still on hand.
6. CSV for each.

## Done when
- [ ] Each breakdown's total equals the sales summary for the same period.
- [ ] Recall leaves out cancelled invoices and subtracts returns.

## Tests
One test per report against a fixed scenario.
