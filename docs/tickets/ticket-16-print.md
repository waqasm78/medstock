# Ticket 16: A4 Invoice Print
PRD: 10.3, 10.13. Branch: `ticket-16-print`

## Show the AI
`sales/models.py`, `views.py`, `urls.py`, `style.css`

## Steps
1. Separate print template without navigation, with `static/css/print.css` (`@page { size: A4; margin: 12mm; }`).
2. Header: business name, address, phone, NTN, STRN, drug licence. Customer block with licence number. Invoice number, date, terms, salesman, area.
3. Columns: #, product and pack, batch, expiry, packs, bonus, price, discount %, tax, amount. One row per batch used; show money once per line.
4. Totals, round off, previous balance and new balance for credit, footer, signature lines.
5. Table header repeats on each page; rows do not split. A Print button calls `window.print()`.
6. Mark drafts "DRAFT" and cancelled invoices "CANCELLED". Never show cost.
7. Previous balance is taken at the time of posting, so a reprint matches the original.

## Done when
- [ ] A 40-line invoice prints cleanly on two pages.
- [ ] Save as PDF from the browser gives the same layout.

## Tests
Page contains number, batch, expiry and totals; no cost text; login required.

**Before coding:** compare with a real invoice from the business and adjust the columns.
