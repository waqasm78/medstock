# Ticket 15: Post an Invoice
PRD: 10.7, 10.9, 3.8, 10.10. Branch: `ticket-15-invoice-post`

## Show the AI
`sales/*.py`, `inventory/logic.py`, `services.py`, `models.py`, `views.py`, `forms.py`, `urls.py`, `base.html`, `dashboard.html`, `tests/test_issue.py`, `test_permissions.py`, `test_acceptance_gaps.py`

## Steps
1. Logic: `split_allocation(allocations, paid, bonus)` (paid packs come first), `validate_posting(...)`.
2. Models: `LineAllocation`, `InvoiceCounter`.
3. `post_invoice(user, invoice, today, override_reason="")` in one transaction:
   - reload the invoice and refuse if it is not a draft (stops double posting)
   - run all checks
   - for each line call `allocate_fefo()` for paid + bonus, creating each ISSUE movement before the next line, so two lines of one product cannot take the same stock
   - set date and number, save allocations, create INVOICE (and PAYMENT if cash) entries
4. Any failure leaves nothing saved and the draft unchanged. Name the short product with `Not enough stock`.
5. Posted invoices are read-only everywhere, admin included.
6. Invoice list with filters: date, customer, status, number.
7. **Retire the Issue screen** so every sale is an invoice. Remove its URL, view, form and template; keep `allocate_fefo`. Replace the Issue button and nav link with New Invoice. Move the FEFO, expiry and controlled-product cases from `test_issue.py` to `test_invoice_post.py`, then delete `test_issue.py` and remove `issue` from the other tests' lists.

## Done when
- [ ] Batches Mar 5, Jan 3, Feb 4: selling 6 takes 3 Jan and 3 Feb.
- [ ] 10 packs + 1 bonus removes 11.
- [ ] One short line means no movements, no entries, no number used.
- [ ] Posting twice creates one set of movements.
- [ ] Cash invoice leaves the balance unchanged; credit invoice raises it by the total.
- [ ] Credit limit, expired licence and Cash Sale on credit are blocked. Owner can override the first two with a reason.

## Tests
`test_invoice_post.py` for each line above, plus a simulated failure halfway.
