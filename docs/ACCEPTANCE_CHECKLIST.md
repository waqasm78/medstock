# MedStock acceptance checklist (PRD section 7)

Run `pytest -v` from the project root. Fill in the date and Pass/Fail yourself.
`gaps` = `tests/test_acceptance_gaps.py`.

| Criterion | Automated test name | Manual check (date) | Result |
|---|---|---|---|
| FEFO: Mar (5), Jan (3), Feb (4); issue 6 takes 3 Jan, 3 Feb | `test_logic.py::test_fefo_prd_example`, `test_issue.py::test_prd_example_through_view` | | |
| Expired batches with stock are never allocated | `test_issue.py::test_expired_batch_ignored` | | |
| Over-issue shows `Not enough stock`, zero movements | `test_issue.py::test_insufficient_stock_creates_zero_movements` | | |
| Expiry today usable; yesterday expired | `test_logic.py::test_is_expired_today_and_yesterday`, `test_issue.py::test_expiry_today_is_allocated` | | |
| Editing or deleting a movement fails (object, queryset, admin) | `test_models.py` ledger tests; `gaps::test_admin_cannot_add_edit_or_delete_movements` | | |
| Anonymous users are redirected to login on every page | `gaps::test_every_app_url_requires_login` | | |
| Staff get 403 on Adjust, Write-off, Return, CSV (no separate valuation page exists) | `gaps::test_every_owner_url_is_403_for_staff` | | |
| Staff cannot issue controlled products | `test_issue.py::test_staff_blocked_on_controlled_product` | | |
| Staff never see purchase prices | `gaps::test_no_purchase_price_on_any_staff_page` | | |
| All seven PRD 3.8 messages appear exactly | `gaps::test_exact_messages_through_the_forms` | | |
| Dashboard counts match the three alert pages | `test_reconciliation.py::test_dashboard_counts_equal_alert_pages` | | |
| Stock = sum of movements for every batch, none below zero | `test_reconciliation.py::test_every_batch_stock_equals_ledger` | | |
| `check` and `makemigrations --check` are clean | `gaps::test_django_check_and_migrations_are_clean` | | |
| GitHub repository is Private, no secrets or database files | Manual only (see SECURITY_CHECKLIST.md) | | |
| A new person can follow README from empty folder to running app | Manual only | | |
