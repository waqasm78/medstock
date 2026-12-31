# Ticket 11: Modern UI and Design System
PRD: 10.14. Depends on: 10. Branch: `ticket-11-ui`

## Why
The Phase 1 screens look dated. Do this before the new screens, so they are built once.

## Show the AI
All of `src/templates/`, `static/css/style.css`, `static/css/` file list, `inventory/templatetags/`, `config/settings.py`, `tests/test_ui_markup.py`

## Design
- **Layout:** left sidebar with icons, grouped (Sales, Stock, Purchases, Money, Reports, Settings). Top bar with page title, main action and user menu. On phones the sidebar opens from a menu button.
- **Look:** light neutral background, white cards, soft borders and shadows, 8 px corners, teal accent `#0f766e`. System font (Segoe UI Variable first). One spacing scale.
- **Dashboard:** stat cards with icons, large quick-action buttons, short alert lists.
- **Tables:** sticky header, row hover, numbers right-aligned with thousands separators, status badges, search and pagination (25 rows).
- **Forms:** two columns on desktop, one on phones, clear labels, errors beside the field, one primary button.
- **Feedback:** success and error messages in one place, friendly empty states, a confirm step for risky actions.

## Steps
1. CSS tokens (colours, spacing, radius) as variables in `tokens.css`; split the rest into `layout.css` and `components.css`.
2. New `base.html` with sidebar and top bar. Move message display there and remove the copies in page templates.
3. Reusable includes: page header, stat card, field, table pagination, empty state, badge.
4. Restyle every Phase 1 page, including login, 403 and CSV.
5. Add `django.contrib.humanize` for number formatting.
6. Icons as local inline SVG. Small plain JavaScript for the menu and confirms only. No framework, CDN or web font.
7. Write `docs/UI_GUIDE.md` (one page) and add to `AI_RULES.md`: every new screen uses these components.
8. Show nav links only for pages that exist. Later tickets add theirs to the right group.

## Keep working
Field names, URL names, messages and permissions do not change. Keep `table-wrap`, the badge classes and the two `btn-large` dashboard buttons that the tests check.

## Done when
- [ ] Every page uses the new layout and components.
- [ ] Usable at 375 px width and on desktop, with no sideways page scroll.
- [ ] Keyboard focus is visible and text contrast is readable.
- [ ] Works with the internet off.
- [ ] All tests pass; Staff pages show no Owner links or costs.
- [ ] The owner has seen it and agreed.

## Tests
Extend `test_ui_markup.py`: sidebar present after login, not on the login page; Owner links hidden from Staff; no external assets.

**Tip:** do the layout and dashboard first, check the look, then restyle the other pages a few at a time.
