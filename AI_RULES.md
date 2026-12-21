# MedStock Project Rules
Inventory management for a medicine business in Pakistan: products, batches with
expiry dates, immutable stock ledger, and alerts.
## Stack
Python 3.12+, Django, SQLite (local dev) / PostgreSQL (production),
pytest + pytest-django, plain CSS, no JS framework.
## Strict Rules
1. One ticket at a time. Output complete files clearly labeled with file paths.
2. Business rules (FEFO, expiry, low stock, validation) live in pure Python
functions in inventory/logic.py with NO Django imports, tested with pytest.
3. Stock is an immutable ledger. StockMovement rows are NEVER edited or deleted.
Fix mistakes with an ADJUSTMENT movement. Stock on hand = sum of movements.
4. Use Decimal for money (PKR), never float.
5. All pages require login. Staff can receive/issue/view. Only Owner can adjust,
write off, view purchase prices/valuation, and manage users.
6. No medical, dosage, substitution, or drug-interaction advice ever.
7. Keep files simple, readable, and under ~200 lines.