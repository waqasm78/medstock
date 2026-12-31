# Ticket 17: Customer Payments, Statements and Ageing
PRD: 10.9, 3.8, 10.10. Branch: `ticket-17-payments`

## Show the AI
`sales/models.py`, `logic.py`, `views.py`, `urls.py`, customer templates, `print.css`

## Steps
1. Logic: `ageing(entries, today)` applying credits oldest first, returning the four buckets and any advance.
2. Receive payment page: customer, amount, method (cash, bank, cheque, other), reference, note. A form token stops double submission.
3. Printable receipt and customer statement for a date range with opening balance, rows and running balance.
4. Owner adjustment entry with a reason, for bounced cheques and corrections.
5. Receivables page: every customer with a balance, buckets, filter by area and salesman, CSV.

## Done when
- [ ] `Amount must be more than zero` for 0 or negative.
- [ ] Invoices of 1,000 (70 days old) and 500 (10 days old) with 1,200 paid leave 300 in 0–30.
- [ ] Statement closing balance equals the customer balance.

## Tests
Pure ageing cases including overpayment; page and permission tests.
