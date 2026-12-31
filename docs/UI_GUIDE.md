# MedStock UI guide
Every new screen uses these.
- Extend `base.html`. Put the page's main action in `{% block page_action %}`.
- Colours and spacing come from `tokens.css`. Layout is in `layout.css`, parts in `components.css`.
- Parts: `.card`, `.cards`, `.panel`, `.btn`, `.btn-primary`, `.table-wrap`, `.badge-*`, `_stat_card.html`.
- Sidebar links use `_nav_link.html`; add a link only when its page exists.
- Messages are shown by `base.html`. Do not repeat them in page templates.
- One primary button per form. No CDN, web font or framework.
