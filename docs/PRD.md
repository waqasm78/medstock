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
