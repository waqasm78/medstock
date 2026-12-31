# MedStock — Product Requirements Document (v1)

**Status:** Draft for owner review
**Stack:** Python 3.12+, Django, SQLite (local) / PostgreSQL (production)

---

## 1. Problem & Users

### 1.1 Problem
A medicine business must know, at any moment, what stock it holds, which batch it came from, and when it expires. Paper registers and spreadsheets make it easy to:

- sell or issue medicine that has already expired,
- issue newer batches while older ones sit and expire,
- run out of fast-moving items without warning,
- lose the history of *who* changed stock and *why*.

MedStock is a simple web app that tracks medicine stock by **batch and expiry date**, issues stock **First-Expiry-First-Out (FEFO)**, keeps a **permanent record of every stock change**, and shows **alerts** for low, near-expiry, and expired stock.

### 1.2 Scope Statement
MedStock tracks **stock only**. It must never give dosage, substitution, or drug-interaction advice.

### 1.3 Users and Permissions

| Capability | Owner | Staff |
|---|---|---|
| Log in / log out | Yes | Yes |
| View dashboard, products, batches, alerts | Yes | Yes |
| Add / edit products and suppliers | Yes | Yes |
| Receive stock | Yes | Yes |
| Issue stock (non-controlled products) | Yes | Yes |
| Issue stock (controlled products) | Yes | **No** |
| Adjust stock | Yes | **No** |
| Write off stock | Yes | **No** |
| Return stock to supplier | Yes | **No** |
| View purchase prices and stock valuation | Yes | **No** |
| Export CSV / import opening stock | Yes | **No** |
| Manage users | Yes | **No** |

**Rules**
- Every page requires login. Unauthenticated visitors are redirected to the login page.
- A Staff user who opens an Owner-only page receives **HTTP 403 Forbidden**.
- Each person has their own login. Staff accounts are never superusers.
- "Owner" means a user in the Owner group, or a superuser.

---

## 2. Data Model

### 2.1 Product
| Field | Type | Notes |
|---|---|---|
| name | text | Required. Brand name. |
| generic_name | text | Optional. |
| strength | text | Optional, e.g. "500 mg". |
| dosage_form | text | Optional, e.g. tablet, syrup, injection. |
| pack_size | text | Optional, e.g. "10 x 10". |
| manufacturer | text | Optional. |
| reorder_level | whole number | 0 or more. Low-stock threshold. |
| is_controlled | yes/no | Default no. Controlled drugs cannot be issued by Staff. |
| is_active | yes/no | Default yes. Inactive products are hidden from Receive and Issue forms but never deleted. |

### 2.2 Supplier
| Field | Type | Notes |
|---|---|---|
| name | text | Required. |
| phone | text | Optional. |
| notes | text | Optional. |

### 2.3 Batch
| Field | Type | Notes |
|---|---|---|
| product | link to Product | Required. |
| batch_number | text | Required. |
| expiry_date | date | Required. |
| purchase_price | decimal (money) | Required. Visible to Owner only. |
| mrp | decimal (money) | Required. Maximum retail price. |
| supplier | link to Supplier | Optional. |
| created_at | date and time | Set automatically. Used as the tie-breaker in FEFO. |

- **Uniqueness:** the pair (product, batch_number) must be unique.
- All money values use **Decimal** (never floating-point), in PKR.
- A batch's quantity is **not stored on the batch**. It is calculated from the ledger (see 2.4).

### 2.4 StockMovement (the immutable ledger)
| Field | Type | Notes |
|---|---|---|
| batch | link to Batch | Required. |
| type | choice | `RECEIPT`, `ISSUE`, `WRITE_OFF`, `ADJUSTMENT`, `RETURN_TO_SUPPLIER` |
| quantity | whole number, signed | **Positive = stock in. Negative = stock out.** Never zero. |
| reference | text | Optional. Bill number, supplier invoice number, or `OPENING`. |
| reason | text | Required for WRITE_OFF and ADJUSTMENT. |
| note | text | Optional free text. |
| created_by | link to User | Set automatically. |
| created_at | date and time | Set automatically. |

**Sign rules by type**

| Type | Sign | Who can create |
|---|---|---|
| RECEIPT | + | Owner, Staff |
| ISSUE | − | Owner, Staff (Staff: non-controlled only) |
| WRITE_OFF | − | Owner |
| ADJUSTMENT | + or − | Owner |
| RETURN_TO_SUPPLIER | − | Owner |

**Ledger principle**
- Movement rows are **never edited and never deleted**, in the app, admin, or code. Any attempt must raise an error.
- Mistakes are corrected by adding a new ADJUSTMENT movement with a reason.
- **Stock on hand for a batch = the sum of its movement quantities.**
- Stock for a batch can never go below zero.

---

## 3. Stock Rules & Error Messages

### 3.1 Definitions
Let **today** be the current local date.

| Term | Definition |
|---|---|
| Expired | `expiry_date < today`. A batch expiring **today** is still usable. |
| Near expiry | Not expired, and `expiry_date` is within **90 days** of today (today up to today + 90 days). |
| Available quantity (product) | Sum of stock on hand across the product's **non-expired** batches. |
| Low stock | `available <= reorder_level`. |
| Out of stock | Available quantity is 0. |

### 3.2 Receive Stock
1. Batch number is required.
2. Quantity must be a whole number of **1 or more**.
3. Expiry date must be in the **future** (later than today).
4. If the (product, batch_number) batch already exists, the entered expiry date must **match** the existing batch's expiry date. Otherwise reject.
5. If the batch does not exist, create it; then create a **RECEIPT** movement (+quantity) with `created_by` set to the logged-in user.
6. The whole operation succeeds or fails as one unit. A failed receipt creates no batch and no movement.

### 3.3 Issue Stock (FEFO)
1. The user picks a product and a quantity (whole number, 1 or more) and may enter a reference (bill number).
2. The system considers only **non-expired** batches that have stock on hand.
3. Batches are ordered by **earliest expiry date first**. If two batches share the same expiry date, the one created earlier goes first.
4. Stock is taken from the first batch until it is used up, then from the next, and so on. One ISSUE movement (negative) is created **per batch used**.
5. If the total available is less than the quantity requested, show **"Not enough stock"** and create **no movements at all**.
6. Staff cannot issue products where `is_controlled` is true.
7. The whole operation succeeds or fails as one unit.

**Worked example**
Batches: expiring March (5 units), January (3), February (4). Issue 6 → take 3 from January and 3 from February. March is untouched.

### 3.4 Expired Stock
- Expired stock is **never issued**.
- It is excluded from available quantity.
- Only the Owner can remove it, with a **WRITE_OFF** movement and a required reason.
- A write-off cannot exceed the batch's stock on hand.

### 3.5 Adjustments (Owner only)
- Used to correct counting mistakes or data-entry errors.
- A reason is required.
- The adjustment cannot make the batch's stock on hand negative.

### 3.6 Return to Supplier (Owner only)
- Creates a negative RETURN_TO_SUPPLIER movement for a chosen batch.
- Cannot exceed the batch's stock on hand.
- The reference (e.g. return note number) is recommended.

### 3.7 Product Validation
- Name is required.
- Reorder level must be a whole number of 0 or more.

### 3.8 Exact Error Messages
These messages are fixed and must appear exactly as written.

| Situation | Message |
|---|---|
| Product name empty | `Name is required` |
| Batch number empty | `Batch number is required` |
| Expiry date today or earlier on a receipt | `Expiry date must be in the future` |
| Quantity missing, zero, negative, or not a whole number | `Quantity must be a whole number of 1 or more` |
| Existing batch but different expiry entered | `Expiry date does not match this batch` |
| Issue requested more than available | `Not enough stock` |
| Reason missing on write-off or adjustment | `Reason is required` |

---

## 4. Alerts & Dashboard

| Page | Shows |
|---|---|
| Low Stock | Active products where available <= reorder_level |
| Near Expiry | Batches with stock on hand that expire within 90 days (not yet expired) |
| Expired | Batches with stock on hand and `expiry_date < today` |

The **Dashboard** shows four counts: total products, low-stock products, near-expiry batches, and expired batches. Each count links to its list.

---

## 5. Screens (v1)

1. Login / Logout
2. Dashboard
3. Product list (search by brand or generic name), Add/Edit product
4. Supplier list, Add supplier
5. Receive Stock
6. Issue Stock
7. Alerts: Low Stock, Near Expiry, Expired
8. Movement history (chronological, filterable by product and batch)
9. Owner only: Adjust Stock, Write-off, Return to Supplier
10. Owner only: CSV export (products, batches, movements) and opening-stock import

**Opening-stock import** accepts a CSV with columns `product_name, batch_number, expiry_date, quantity, purchase_price, mrp`. Every row is validated before anything is saved; if any row fails, nothing is imported. Valid rows create RECEIPT movements with reference `OPENING`.

---

## 6. Non-Functional Requirements

- **Local-first:** runs on a Windows computer with SQLite, no internet needed for normal use.
- **Phone-friendly:** tables scroll horizontally on small screens; Receive and Issue buttons are large.
- **Simple:** plain HTML/CSS, no JavaScript framework.
- **Security:** private repository, no secrets in Git, strong unique passwords, DEBUG off in production.
- **Backups:** weekly CSV exports stored on a separate drive or cloud, in addition to database backups.
- **Testability:** all business rules live in pure Python functions with automated tests.

---

## 7. Acceptance Criteria

- [ ] FEFO: batches expiring Mar (5), Jan (3), Feb (4); issuing 6 takes 3 from Jan and 3 from Feb.
- [ ] Expired batches with stock are never allocated on issue.
- [ ] Issuing more than available shows "Not enough stock" and creates zero movements.
- [ ] Expiry today is usable; expiry yesterday is expired.
- [ ] Editing or deleting a StockMovement raises an error.
- [ ] Unauthenticated users are redirected to login.
- [ ] Staff receive HTTP 403 on Adjust, Write-off, Return to Supplier, CSV, and valuation pages.
- [ ] Staff cannot issue controlled products.
- [ ] Staff never see purchase prices.
- [ ] Every error message matches section 3.8 exactly.
- [ ] Dashboard counts match the three alert pages.

---

## 8. Out of Scope (v1)

- No patient or prescription data.
- No tax or invoicing.
- No barcode scanners.
- No automated AI APIs (AI helpers are used manually, outside the app).
- No medical, dosage, substitution, or drug-interaction advice, ever.
- No two-way sync between local SQLite and online PostgreSQL.

---

## 9. Open Questions for the Owner

1. Which records does your drug licence or regulator require for controlled drugs (e.g. a separate register)?
2. Should the 90-day near-expiry window be configurable later?
3. Should a product with several suppliers over time show a supplier history? (v1 stores supplier per batch only.)


---

## 10. Phase 2 (tickets 10–24)

Sections 1–9 above describe Phase 1. Where they differ from section 10, section 10 wins for Phase 2.

### 10.1 Goal and decisions

Run a distributor or wholesaler end to end: buy, stock, sell, collect, pay and report. Full packs only. One trade price per product with editable discount and bonus. Cash and credit customers. Salesman and area on invoices, no mobile order app. A4 printing. FBR fields are stored but nothing is sent. The Phase 1 Issue screen is replaced by invoices, so every sale is recorded with its price.

### 10.2 Permissions

| Capability | Owner | Staff |
|---|---|---|
| Create, post and print invoices | Yes | Yes |
| Change trade price on a line | Yes | No |
| Discount | Any | Up to the limit in Settings |
| Bonus packs | Any | Up to the product's scheme |
| Sell over credit limit or to an expired drug licence | Yes, with reason | No |
| Record customer payments | Yes | Yes |
| Cancel invoices, accept returns, refund | Yes | No |
| Add and edit customers | Yes | Yes (not credit limit, discount, opening balance) |
| Enter purchase bills | Yes | Yes (cannot open after posting) |
| Supplier accounts, expenses, reports, settings | Yes | No |

### 10.3 Data model

**Changes to existing tables.** Product adds trade_price, tax_rate % (default 0), scheme_buy, scheme_free, hs_code. StockMovement adds unit_cost (4 decimals) and the types SALES_RETURN (+) and SALE_CANCEL (+), Owner only.

#### Sales
- **ShopSettings** (one row): business name, address, phone, NTN, STRN, drug licence number, invoice footer, staff maximum discount %, round to whole rupee, short-expiry warning days (90).
- **Area**, **Salesman**.
- **Customer**: name, address, phone, area, salesman, drug licence number and expiry, NTN, STRN, CNIC, credit limit, default discount %, active. Includes a built-in "Cash Sale" customer.
- **Invoice**: number, date, customer, salesman, area, cash or credit, draft/posted/cancelled, totals, round off, user, posted time, override and cancel reasons, fbr_number, fbr_status.
- **InvoiceLine**: product, quantity, bonus, price, discount %, tax rate, amounts.
- **LineAllocation**: line, batch, paid packs, bonus packs, unit cost, movement.
- **SalesReturn**, **ReturnLine**: invoice, allocation, packs, reason, credit.
- **CustomerEntry** (never edited): OPENING, INVOICE, PAYMENT, RETURN, CANCEL, REFUND, ADJUSTMENT. Signed amount; positive means the customer owes more.

#### Purchases and expenses
- **PurchaseBill**, **PurchaseLine**: supplier, bill number and date; product, batch, expiry, paid and bonus packs, cost per pack, discount %, MRP.
- **SupplierEntry** (never edited): OPENING, BILL, PAYMENT, RETURN, ADJUSTMENT. Positive means we owe more.
- **ExpenseCategory**, **Expense** (never edited; corrected by reversal).
- **PriceChange**: product, old, new, user, time.

### 10.4 Cost

A receipt stores what was paid per pack (with bonus: net amount ÷ all packs). Other movements use the batch's weighted average cost. Returns and cancellations come back at the cost they left at. Batch value = sum of quantity × unit_cost, or 0 with no stock.

### 10.5 Invoice amounts

`gross = quantity × price`, `discount = gross × discount%`, `net = gross − discount`, `tax = net × tax%`, `total = net + tax`. Money rounds to 2 places, half up. Bonus packs are free. With rounding on, the total goes to the nearest rupee and the difference shows as "Round off".
Example: 10 × 85.00 less 5% = 807.50; 3 × 112.50 = 337.50; total 1,145.00.
Confirm the tax basis and rates with a consultant; some medicines are taxed on retail price.

### 10.6 Bonus schemes

Suggested bonus = floor(quantity ÷ scheme_buy) × scheme_free.

### 10.7 Posting an invoice

All or nothing: check stock for paid and bonus packs, pick batches by FEFO, create movements, number it (`INV-2027-000001`, never reused), create account entries. A cash invoice also records its payment. Drafts do not reserve stock. Posted invoices are never edited.

### 10.8 Cancel and return

Owner only, reason required. Cancel only without returns: same batches restored, account reversed, cash refunded. A return cannot exceed packs sold less already returned; credit is the returned paid packs' share of the line.

### 10.9 Credit and ageing

Block a credit sale when balance + total > credit limit (0 means no credit). Payments clear the oldest invoices first. Ageing buckets: 0–30, 31–60, 61–90, over 90 days.

### 10.10 New error messages (in addition to 3.8)

| Situation | Message |
|---|---|
| No customer | `Customer is required` |
| Empty invoice | `Add at least one item` |
| No price | `Trade price is missing for this product` |
| Discount over limit | `Discount is above your limit` |
| Bonus over scheme | `Bonus is above the scheme` |
| Over credit limit | `Credit limit exceeded` |
| Licence expired | `Drug licence has expired` |
| Cash Sale on credit | `Cash Sale cannot buy on credit` |
| Return too large | `Return is more than the quantity sold` |
| Amount 0 or less | `Amount must be more than zero` |
| Cancel after return | `This invoice has returns and cannot be cancelled` |

### 10.11 Reports

Periods: today, yesterday, this week (from Monday), last week, last 7 days, this month, last month, custom.

| Report | Shows |
|---|---|
| Stock value | At cost, trade price and MRP; today or a past date; expired apart |
| Sales summary | Gross, discounts, returns, net, tax, cost, gross profit; cash and credit |
| Sales by product, customer, salesman, area | Packs, bonus, net, profit |
| Daily cash | Received, paid and expenses by method |
| Receivables and payables | Balances; ageing for customers |
| Expiry | Expiring in 30/60/90/180 days; write-off loss |
| Slow and dead stock | No sale in 60/90/180 days |
| Reorder | Suggested quantity from last 30 days' sales |
| Batch recall | Every customer who received a batch |

Net sales = invoices dated in the period minus returns dated in the period, without tax. Cancelled invoices do not count. All export to CSV.

### 10.12 Profit and loss

Monthly, calendar year, July–June year or custom.
```
Sales - discounts - returns = Net sales
- Cost of goods sold = Gross profit
+ Other income  +/- round off  +/- stock adjustments  +/- supplier return difference
- write-offs - bad debts - expenses by category = Net profit
```
Purchases become cost only when sold. Tax, opening balances and owners' drawings are left out. This is not audited accounts or a tax return.

### 10.13 Non-functional

- 5 users at once without lost or doubled stock; a 30-line invoice posts in under 3 seconds.
- Starts with Windows, daily backup with a tested restore.
- Remote access through a free private network that allows business use.
- No JavaScript framework or internet assets.

### 10.14 User interface

Grouped sidebar, top bar, cards and badges; shared components on every screen; dashboard with quick actions; lists with search and pages; thousands separators; light theme.

### 10.15 Acceptance criteria

- [ ] Each invoice posts completely or not at all, and cannot post twice.
- [ ] Cancel and return restore the right batches and balances.
- [ ] Balances equal the sum of their entries.
- [ ] Report totals match the underlying documents; old reports do not change when prices do.
- [ ] A backup restores successfully.

### 10.16 Out of scope (replaces section 8 for Phase 2)

FBR transmission, full accounting (general ledger, balance sheet, depreciation, payroll), mobile order app, loose strips or tablets, barcode scanning, multiple warehouses, SMS/WhatsApp, online hosting and sync, patient data, automated AI APIs, medical advice.

**FBR warning:** if the business has an STRN, FBR e-invoicing is mandatory. MedStock sends nothing to FBR. Settle this with a tax consultant before using its invoices as sales tax invoices.

### 10.17 Open questions

1. Sales tax registered? Which products are taxed, and on what basis?
2. Must advance income tax be charged to some customers? (Not built.)
3. What must a controlled-drug register contain?
4. May Staff sell batches close to expiry? (Now: warning only.)
5. Block or only warn for an expired drug licence? (Now: Staff blocked.)
