# Ticket 14: Draft Invoices with Multiple Items
PRD: 10.2, 10.5, 10.6, 3.8, 10.10. Branch: `ticket-14-invoice-draft`

## Show the AI
`sales/models.py`, `inventory/models.py`, `money.py`, `logic.py` (suggested_bonus), `permissions.py`, `base.html`, `style.css`

## Steps
1. `sales/logic.py` first: `line_amounts(qty, price, discount, tax)`, `invoice_totals(lines, round_rupee)`, `validate_line(...)`.
2. Models: `Invoice` (status DRAFT), `InvoiceLine`.
3. New invoice page: choose customer and terms; salesman, area and discount fill in from the customer.
4. Draft page: add one line at a time (product, packs, bonus, discount), edit or remove lines, running totals. Plain form posts, so it works without JavaScript. A small script to filter the product list is fine.
5. Show for each product: available packs and earliest expiry. Warn if it is inside the short-expiry window.
6. Price comes from the product. Staff limits from PRD 10.2 are checked on the server. Controlled products: Owner only.
7. Drafts can be deleted. Drafts do not touch stock or accounts.

## Done when
- [ ] The example in PRD 10.5 totals 1,145.00.
- [ ] 807.50 with rounding on gives 808 and round off 0.50.
- [ ] `Trade price is missing for this product`, `Discount is above your limit`, `Bonus is above the scheme` appear exactly.
- [ ] No stock movement or account entry exists after saving a draft.

## Tests
Pure tests for amounts and limits. Page tests for add, edit, remove and staff restrictions.
