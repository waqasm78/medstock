# Ticket 20: Stock Value, Sales, Profit and Dashboard
PRD: 10.11. Branch: `ticket-20-reports`

## Show the AI
`sales/models.py`, `inventory/models.py`, `services.py`, `logic.py`, `money.py`, `dashboard.html`, `csv_logic.py` (for `safe_cell`)

## Steps
1. `reports/logic.py`: `period_range(name, today, start, end)` and the summary calculations.
2. Stock value page: cost, trade and MRP totals, "as of" date, expired shown apart, drill down to batches.
3. Sales summary page with period buttons and custom dates.
4. Daily cash page: customer receipts, supplier payments, refunds, by method.
5. Owner dashboard: sales today and this month, profit this month, stock value, receivables, payables, alert counts. Staff dashboard keeps alerts and shows today's invoice count only.
6. CSV export on each page. All Owner only.

## Done when
- [ ] Each period gives correct dates, including 1 January and a Monday.
- [ ] Report totals equal the sum of the listed invoices minus returns.
- [ ] Stock value equals the sum of batch values, and a past date ignores later movements.
- [ ] Changing a trade price or cost later does not change past sales or profit.

## Tests
Pure period tests; a fixed scenario with hand-worked totals; 403 and no-cost-for-Staff checks.
