# MedStock go-live checklist

## Before opening stock
- [ ] `pytest -v` passes and `ACCEPTANCE_CHECKLIST.md` is filled in
- [ ] `SECURITY_CHECKLIST.md` is complete
- [ ] Products added with their reorder levels and controlled-drug flags
- [ ] Staff accounts created and tested

## Opening stock
- [ ] Backup taken before the import
- [ ] Opening stock imported **once**
- [ ] Every batch checked against a physical shelf count (date: ________)

## Two-week parallel run
Keep the paper/Excel records as well. Compare counts at least twice a week.

| Date | Products counted | Differences | Cause and fix | Checked by |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |
| | | | | |

Fix a wrong count with an **Adjust** entry and a reason, never by editing the database.

## Sign-off
Owner name: ____________________  Date: ____________  Signature: ____________
