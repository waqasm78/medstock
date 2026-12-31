# Ticket 21: Expenses and Profit & Loss Statement
PRD: 10.12. Branch: `ticket-21-profit-loss`

## Show the AI
`reports/*.py`, `sales/models.py`, `purchasing/models.py`, `inventory/models.py`, `money.py`, `permissions.py`

## Steps
1. The `reports` app keeps no models. Put `ExpenseCategory` and `Expense` in a new app `expenses`.
2. Categories to start with: Salaries, Rent, Utilities, Fuel and delivery, Salesman commission, Office, Bank charges, Other income (marked as income), Other.
3. `Expense`: date (may be in the past, never in the future), category, amount, method, note, user, created time. Never edited or deleted. A mistake is corrected with a reversing entry and a reason.
4. Customer adjustments get a "bad debt" tick box.
5. `reports/logic.py`: `profit_and_loss(figures)`, pure, and `fiscal_year(date)` for July to June.
6. P&L page (Owner): a month, a calendar year, a July–June year or custom dates. Views: single period with the previous one beside it, or 12 months side by side with a total. Print on A4 (landscape for 12 months) and export CSV.
7. Add expenses to the Daily cash report.

## Done when
- [ ] Sales 100,000, discount 5,000, returns 3,000, cost 70,000, write-off 1,000, expenses 8,000 gives gross profit 22,000 and net profit 13,000.
- [ ] The 12 monthly columns add up to the year total.
- [ ] 30 June and 1 July fall in different July–June years.
- [ ] A purchase bill does not change profit until the stock is sold or written off.
- [ ] Staff get 403.

## Tests
Pure tests for the two functions; one fixed scenario with hand-worked figures.
