# Ticket 19: Purchase Bills and Supplier Accounts
PRD: 10.3, 10.4. Branch: `ticket-19-purchases`

## Show the AI
`inventory/models.py`, `services.py`, `owner_services.py`, `logic.py`, `money.py`, `permissions.py`, `base.html`

## Steps
1. Models in `purchasing`: `PurchaseBill` (draft/posted), `PurchaseLine`, append-only `SupplierEntry`.
2. Logic: `purchase_line(cost, paid, bonus, discount)` returning net amount and cost per pack.
3. Multi-line draft entry like invoices. Posting creates or finds batches (`validate_receipt` rules), RECEIPT movements and a BILL entry, all or nothing.
4. The same supplier and bill number cannot be posted twice.
5. If an existing batch has a different MRP, warn and keep the old one.
6. Supplier payments, opening balance, statement and payables (Owner).
7. Return to supplier also creates a RETURN entry at batch average cost. Owner can edit the amount before saving if the supplier credits a different sum.
8. Keep the old Receive screen for corrections and free stock, label it "Stock in (no bill)", and list those receipts in an Owner page.

## Done when
- [ ] 100 paid + 10 bonus at 55 gives 110 packs at cost 50.00 and a payable of 5,500.
- [ ] One bad line saves nothing.
- [ ] Staff can enter and post a bill but cannot open it afterwards.

## Tests
`test_purchases.py` including duplicate bill, rollback and supplier balance.
