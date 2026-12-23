# MedStock manual AI helper checklist

These helpers are used in a browser, outside the app. The AI only drafts; a person checks.
Prompts are in `ai/prompts/`.

## Never (all workflows)
- Paste AI output into the database.
- Trust an AI total or calculation.
- Ask the AI about dosage, substitution or drug interactions.
- Send patient or customer details.

## 1. Invoice to draft CSV (`invoice_to_csv.md`)
| Done | When | Check |
|---|---|---|
| [ ] | Before | Photo shows only the supplier's lines: no patient or customer names, no phone numbers |
| [ ] | Before | Purchase prices are covered, unless you accept sharing them |
| [ ] | After | Saved as `data/sample/draft_invoice.csv` (edit in VS Code or Notepad; Excel can change dates and batch numbers) |
| [ ] | After | **Every row** compared with the paper invoice; number of rows matches |
| [ ] | After | Blanks filled by hand from the paper invoice or the pack |
| [ ] | After | Product names match MedStock exactly (new products added first) |
| [ ] | Import | Only through the Owner's **CSV / Backup** import screen |
| [ ] | After import | Movements in History match the paper invoice; paper invoice kept |

**Note:** the import screen is built for opening stock. It records the reference as `OPENING`,
saves no supplier or bill number, and rejects batches that already exist. For a routine delivery,
use **Receive Stock** and type from your checked draft instead.

## 2. Reorder note (`reorder_note.md`)
| Done | When | Check |
|---|---|---|
| [ ] | Before | List has names and quantities only: no prices, no phone numbers |
| [ ] | After | Every product and quantity matches your list |
| [ ] | After | You send the message yourself |

## 3. Weekly expiry summary (`weekly_expiry_summary.md`)
| Done | When | Check |
|---|---|---|
| [ ] | Before | Purchase price, MRP and supplier columns deleted |
| [ ] | Before | Today's date filled in |
| [ ] | After | Every row compared with the Near Expiry, Expired and Low Stock pages |

## Dry run (once, on a test copy, never on live data)
Stop the server, then from the project root:

```
mkdir ..\medstock-dryrun
robocopy src ..\medstock-dryrun\src /E
copy .env.local ..\medstock-dryrun\
copy db.sqlite3 ..\medstock-dryrun\
cd ..\medstock-dryrun
python src\manage.py runserver
```

The copy uses its own `db.sqlite3`, so your real stock is not touched.

1. Add three products: `Sample Tablet A`, `Sample Syrup B`, `Sample Capsule C`.
2. Make a fake three-line invoice for them, with the third expiry unreadable. Run the invoice prompt.
3. Check that the AI left that expiry blank, then import. Expected: `Row 3: Invalid date`, nothing imported.
4. Fill in a future date, import again. Expected: `Imported 3 rows.`
5. Check the three quantities in History.
6. Stop the server, `cd` back to the project folder and delete `medstock-dryrun`.
