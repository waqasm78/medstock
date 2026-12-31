# Ticket 12: Trade Price, Bonus Scheme and True Cost
PRD: 10.3, 10.4, 10.6. Branch: `ticket-12-pricing`

## Show the AI
`inventory/models.py`, `logic.py`, `services.py`, `owner_services.py`, `forms.py`, product templates, `tests/test_receive.py`

## Steps
1. Logic: `average_cost(movements)` from (quantity, unit_cost) pairs; `batch_value(movements)` (0 when stock is 0); `suggested_bonus(qty, buy, free)`.
2. Product: add `trade_price`, `tax_rate`, `scheme_buy`, `scheme_free`, `hs_code`. Only Owner can see or change price, tax and scheme on an existing product's edit form.
3. StockMovement: add `unit_cost` (max_digits 14, decimal_places 4).
4. In `StockMovement.save()`, when `unit_cost` is empty: RECEIPT uses `batch.purchase_price`; all others use the batch's average cost. Existing services then need no change.
5. `receive_stock` passes the entered purchase price as `unit_cost`, so a second receipt at a new price is recorded correctly.
6. Calculate costs in Python with `Decimal`. Do not use SQLite `SUM` on money.
7. Log price changes: `PriceChange(product, old, new, user, time)`.
8. CSV import for products (Owner): name, generic_name, strength, dosage_form, pack_size, manufacturer, reorder_level, trade_price. All rows or none.

## Done when
- [ ] Receive 10 at 100, then 10 at 120 in one batch: average 110, value 2,200. Write off 5: value 1,650.
- [ ] Staff never see cost, and cannot change trade price by crafting a POST.
- [ ] Buy 10 get 1 suggests 2 on 25 packs.

## Tests
Pure tests for the three functions, including zero stock and scheme_buy 0. Database tests for the example above. All old tests still pass.
