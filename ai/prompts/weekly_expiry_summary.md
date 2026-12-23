# Prompt: weekly expiry summary

Prepare the two lists first (Owner login, **CSV / Backup**):

1. `batches.csv`: keep only `product_name, batch_number, expiry_date, stock`.
   Delete the `purchase_price`, `mrp` and `supplier` columns.
2. `products.csv`: keep only `name, reorder_level, is_active`.
   (`batches.csv` has no reorder level, so this second list is needed.)

Fill in today's date, paste both lists where shown, then paste everything into the chat.

```
You are helping with a weekly stock review.

Rules:
- Use only the supplied data below. Do not invent or estimate any number.
- No medical advice, and no dosage or substitution suggestions.
- A batch is expired if expiry_date is before TODAY. A batch expiring TODAY is not expired.
- A product's available quantity is the sum of stock of its batches that are not expired.
  A product with no batches has 0.
- A product is low if it is active and available <= reorder_level.

Give me:
1. The five non-expired batches with stock above 0 that expire soonest.
2. Separately, any expired batches that still have stock.
3. Low products, showing available quantity and reorder level.
4. A short weekly stock-review checklist.

TODAY: <YYYY-MM-DD>

BATCHES:
<paste here>

PRODUCTS:
<paste here>
```

Check the results against the app's **Near Expiry**, **Expired** and **Low Stock** pages.
If they disagree, the app is right.
